"""
clova-to-markdown: Convert ClovaNote transcripts to clean Markdown
"""

import re
import json
import argparse
from pathlib import Path
from datetime import datetime


class ClovaConverter:
    """Converts ClovaNote exported files to clean Markdown."""

    # Filler words to remove (Korean speech patterns)
    FILLERS = [
        r'\b(어+|아+|음+|에+|그+|저+|뭐+)\b',
        r'\b(이제|그래서|그러니까|그리고|근데|아무튼)\s+(?=\1)',  # repeated connectors
        r'\.{2,}',  # ellipsis
    ]

    def __init__(self, clean_fillers: bool = True, add_frontmatter: bool = True,
                 language: str = 'ko'):
        self.clean_fillers = clean_fillers
        self.add_frontmatter = add_frontmatter
        self.language = language

    def convert_file(self, input_path: Path, output_path: Path | None = None) -> str:
        """Convert a single ClovaNote file to Markdown."""
        content = input_path.read_text(encoding='utf-8')

        # Detect format
        if input_path.suffix == '.json':
            markdown = self._convert_json(content, input_path.stem)
        else:
            markdown = self._convert_txt(content, input_path.stem)

        # Write output
        if output_path is None:
            output_path = input_path.with_suffix('.md')

        output_path.write_text(markdown, encoding='utf-8')
        print(f"✅ Converted: {input_path.name} → {output_path.name}")
        return markdown

    def convert_directory(self, input_dir: Path, output_dir: Path | None = None) -> list[Path]:
        """Convert all ClovaNote files in a directory."""
        if output_dir is None:
            output_dir = input_dir / 'markdown'
        output_dir.mkdir(exist_ok=True)

        files = list(input_dir.glob('*.txt')) + list(input_dir.glob('*.json'))
        results = []

        for f in sorted(files):
            out = output_dir / f.with_suffix('.md').name
            self.convert_file(f, out)
            results.append(out)

        print(f"\n🎉 Done! {len(results)} files converted to {output_dir}")
        return results

    def _convert_txt(self, content: str, title: str) -> str:
        """Convert plain text transcript format."""
        lines = content.strip().split('\n')
        segments = []
        current_speaker = None
        current_text = []
        current_time = None

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Match timestamp pattern: [00:00:00] or 00:00 or (00:00)
            time_match = re.match(r'[\[\(]?(\d{1,2}:\d{2}(?::\d{2})?)[\]\)]?\s*(.*)', line)

            # Match speaker pattern: Speaker 1: or 화자1: or [A]:
            speaker_match = re.match(r'^(?:\[?([^:\]]+)\]?:\s*)(.*)', line)

            if time_match:
                current_time = time_match.group(1)
                text = time_match.group(2).strip()
                if text:
                    current_text.append(text)
            elif speaker_match:
                # Save previous segment
                if current_text:
                    segments.append({
                        'speaker': current_speaker,
                        'time': current_time,
                        'text': ' '.join(current_text)
                    })
                    current_text = []

                current_speaker = speaker_match.group(1).strip()
                text = speaker_match.group(2).strip()
                if text:
                    current_text.append(text)
            else:
                current_text.append(line)

        # Don't forget last segment
        if current_text:
            segments.append({
                'speaker': current_speaker,
                'time': current_time,
                'text': ' '.join(current_text)
            })

        return self._build_markdown(segments, title)

    def _convert_json(self, content: str, title: str) -> str:
        """Convert JSON format ClovaNote export."""
        data = json.loads(content)
        segments = []

        # Handle different ClovaNote JSON structures
        utterances = data.get('utterances', data.get('segments', data.get('results', [])))

        for utt in utterances:
            speaker = utt.get('spk', utt.get('speaker', utt.get('speakerId', 'Speaker')))
            text = utt.get('msg', utt.get('text', utt.get('transcript', '')))
            start_time = utt.get('startAt', utt.get('start', 0))

            # Convert milliseconds to MM:SS
            if isinstance(start_time, (int, float)) and start_time > 1000:
                seconds = start_time // 1000
                time_str = f"{seconds // 60:02d}:{seconds % 60:02d}"
            else:
                time_str = str(start_time)

            segments.append({
                'speaker': f"Speaker {speaker}" if str(speaker).isdigit() else str(speaker),
                'time': time_str,
                'text': text
            })

        return self._build_markdown(segments, title)

    def _build_markdown(self, segments: list[dict], title: str) -> str:
        """Build final Markdown document from segments."""
        parts = []

        # Frontmatter
        if self.add_frontmatter:
            now = datetime.now().strftime('%Y-%m-%d')
            speakers = list({s['speaker'] for s in segments if s['speaker']})
            parts.append(f"""---
title: "{title}"
date: {now}
source: ClovaNote
speakers: {json.dumps(speakers, ensure_ascii=False)}
tags: ["transcript", "recording"]
---
""")

        # Title
        parts.append(f"# {title}\n")

        # Group consecutive same-speaker segments
        grouped = []
        for seg in segments:
            if grouped and grouped[-1]['speaker'] == seg['speaker']:
                grouped[-1]['text'] += ' ' + seg['text']
            else:
                grouped.append(dict(seg))

        # Write content
        current_speaker = None
        for seg in grouped:
            text = seg['text'].strip()
            if not text:
                continue

            if self.clean_fillers:
                text = self._remove_fillers(text)

            if seg['speaker'] and seg['speaker'] != current_speaker:
                current_speaker = seg['speaker']
                time_tag = f" `{seg['time']}`" if seg['time'] else ""
                parts.append(f"\n**{current_speaker}**{time_tag}\n")

            parts.append(f"{text}\n")

        return '\n'.join(parts)

    def _remove_fillers(self, text: str) -> str:
        """Remove speech fillers and clean up text."""
        for pattern in self.FILLERS:
            text = re.sub(pattern, '', text)

        # Fix multiple spaces
        text = re.sub(r' {2,}', ' ', text)
        # Fix spacing before punctuation
        text = re.sub(r' ([.,?!])', r'\1', text)

        return text.strip()


def main():
    parser = argparse.ArgumentParser(
        description='🎙️ Convert ClovaNote transcripts to clean Markdown',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python converter.py recording.txt
  python converter.py recording.json -o output.md
  python converter.py --dir ./recordings --output ./markdown
  python converter.py recording.txt --no-clean --no-frontmatter
        """
    )
    parser.add_argument('input', nargs='?', help='Input file (.txt or .json)')
    parser.add_argument('-o', '--output', help='Output file path')
    parser.add_argument('--dir', help='Convert all files in directory')
    parser.add_argument('--output-dir', help='Output directory for batch conversion')
    parser.add_argument('--no-clean', action='store_true', help='Skip filler word removal')
    parser.add_argument('--no-frontmatter', action='store_true', help='Skip YAML frontmatter')
    parser.add_argument('--language', default='ko', choices=['ko', 'en'], help='Language')

    args = parser.parse_args()

    converter = ClovaConverter(
        clean_fillers=not args.no_clean,
        add_frontmatter=not args.no_frontmatter,
        language=args.language
    )

    if args.dir:
        converter.convert_directory(
            Path(args.dir),
            Path(args.output_dir) if args.output_dir else None
        )
    elif args.input:
        converter.convert_file(
            Path(args.input),
            Path(args.output) if args.output else None
        )
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
