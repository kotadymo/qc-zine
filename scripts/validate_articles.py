"""Check Blogger article structure, metadata and answer keys, and report text counts."""

import argparse
from collections import Counter
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
POSTS = ROOT / "blog" / "posts"
VOID_TAGS = set("area base br col embed hr img input link meta param source track wbr".split())
HEADER_REQUIRED = ("検索向け説明文", "ラベル", "ステータス", "使用データ", "アイキャッチ予定")
AVATAR_ROOT = "https://raw.githubusercontent.com/kotadymo/blog-img/main/qc/icon/"
CHOICES = r"<ol\b[^>]*>(?:(?!</?ol\b).)*</ol>"
EXERCISE = re.compile(rf"({CHOICES})\s*<details\b[^>]*>(.*?)</details>", re.S)
EXAM_SECTION = re.compile(r"<h2>大問(\d+)[^<]*</h2>(.*?)(?=<h2>|$)", re.S)
EXAM_QUESTION = re.compile(r"<h[34]>(\d+-\d+)[^<]*</h[34]>\s*(<ol\b[^>]*>.*?</ol>)", re.S)
EXAM_KEY = re.compile(r"<strong>(\d+-\d+)[：:]\s*正解\s*([0-9]+)")
EXAM_EXTRA = re.compile(r"<h4>追加([A-C]|\d{2})[：:][^<]*</h4>\s*<p>.*?</p>\s*<details\b[^>]*>\s*<summary>.*?</summary>\s*<p>(.+?)</p>\s*</details>", re.S)
ANSWER = re.compile(r"正解\s*[:：]?\s*([0-9]+)")
MATH = re.compile(r"\\(\(|\)|\[|\])")
NEXT_EPISODE = re.compile(r"次回[、：:\s]*第\s*(\d{1,3})\s*話(?:「([^」]+)」)?")
BLOGGER_TITLE = re.compile(r"^Bloggerタイトル: (.*)【\d{3}】$", re.M)


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []
        self.counts = Counter()
        self.visible = []
        self.heading_level = 1

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        self.counts[tag] += 1
        if tag == "article" and "qc-series-article" not in attrs.get("class", "").split():
            self.errors.append("article missing qc-series-article class")
        if tag == "img" and "dialogue-avatar" in attrs.get("class", "").split():
            valid_src = attrs.get("src") in {
                f"{AVATAR_ROOT}icon-maki.webp", f"{AVATAR_ROOT}icon-doctor.webp"
            }
            if not valid_src or not attrs.get("alt"):
                self.errors.append("invalid dialogue avatar src or missing alt")
        if tag == "summary" and self.stack[-1:] != ["details"]:
            self.errors.append("summary must be a direct child of details")
        if re.fullmatch(r"h[1-6]", tag):
            level = int(tag[1])
            if level < 2 or level > 4 or level > self.heading_level + 1:
                self.errors.append(f"unexpected heading level {tag}")
            self.heading_level = level
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if self.stack[-1:] != [tag]:
            self.errors.append(f"line {self.getpos()[0]}: unexpected </{tag}>")
        else:
            self.stack.pop()

    def handle_data(self, data):
        excluded = {"svg", "style", "script"}
        if "article" in self.stack and excluded.isdisjoint(self.stack):
            self.visible.append(data)


def exam_sections(text):
    return EXAM_SECTION.findall(text)


def metrics(text):
    """Count non-whitespace visible characters and question groups."""
    parsed = ArticleParser()
    parsed.feed(text)
    parsed.close()
    characters = len(re.sub(r"\s+", "", "".join(parsed.visible)))
    exam = exam_sections(text)
    questions = sum(len(EXAM_QUESTION.findall(section)) for _, section in exam)
    return parsed, characters, questions + len(EXAM_EXTRA.findall(text)) if exam else len(EXERCISE.findall(text))


def validate_math(text):
    ending = None
    start = 0
    for match in MATH.finditer(text):
        delimiter = match[1]
        if ending is None and delimiter in "([":
            ending = ")" if delimiter == "(" else "]"
            start = match.end()
        elif delimiter == ending:
            balance = 0
            for brace in re.findall(r"(?<!\\)[{}]", text[start:match.start()]):
                balance += 1 if brace == "{" else -1
                if balance < 0:
                    return "MathJax closing brace without an opening brace"
            if balance:
                return "unbalanced MathJax braces"
            ending = None
        else:
            return f"unexpected MathJax delimiter {match[0]}"
    if ending:
        return "unclosed MathJax expression"
    return None


def validate_answer(label, choices, answer, errors):
    choice_count = len(re.findall(r"<li(?:\s[^>]*)?>", choices))
    if not answer or not 1 <= int(answer) <= choice_count:
        errors.append(f"question {label}: missing or invalid answer number")


def validate(post, learning_units, title_by_episode):
    text = post.read_text(encoding="utf-8")
    parsed, characters, question_count = metrics(text)
    errors = parsed.errors.copy()
    warnings = []
    if parsed.stack:
        errors.append(f"unclosed tags: {parsed.stack}")
    if parsed.counts["article"] != 1:
        errors.append("expected exactly one article element")
    comment = re.match(r"\s*<!--(.*?)-->", text, re.S)
    fields = dict(re.findall(r"^([^:\n]+):\s*(\S[^\n]*)", comment[1], re.M)) if comment else {}
    ep = post.name[:3]
    for field, expected in (
        ("記事番号", ep), ("ファイル名", post.name), ("パーマリンク", post.stem)
    ):
        if fields.get(field) != expected:
            errors.append(f"invalid metadata field {field}")
    for field in HEADER_REQUIRED:
        if not fields.get(field):
            errors.append(f"missing metadata field {field}")
    if f"【{ep}】" not in fields.get("Bloggerタイトル", ""):
        errors.append("missing or inconsistent title number")
    if fields.get("共通CSS") != "blog/css/blogger-dialogue.css":
        errors.append("unexpected shared CSS path")
    unknown_units = set(re.findall(r"\bM\d{3}\b", fields.get("対応学習単位", ""))) - learning_units
    if unknown_units:
        errors.append(f"unknown learning units: {sorted(unknown_units)}")
    if text.count("<!-- アイキャッチ挿入位置 -->") != 1:
        errors.append("expected one eyecatch insertion marker")
    exam = exam_sections(text)
    if ep == "069":
        extra = EXAM_EXTRA.findall(text)
        expected_extra = ["A", "B", "C"] + [str(i) for i in range(16, 51)]
        if [key for key, _ in extra] != expected_extra:
            errors.append("unexpected mock exam supplementary question sequence")
        if any(not unescape(re.sub(r"<[^>]+>", "", answer)).strip() for _, answer in extra):
            errors.append("empty supplementary answer")
        if len(exam) + len(extra) != parsed.counts["details"] or parsed.counts["summary"] != len(exam) + len(extra):
            errors.append("missing or mismatched mock exam answer groups")
        if [section for section, _ in exam] != ["1", "2", "3"]:
            errors.append("expected three mock exam sections")
        for section_number, section in exam:
            questions = EXAM_QUESTION.findall(section)
            keys = EXAM_KEY.findall(section)
            expected = [f"{section_number}-{i}" for i in range(1, 5)]
            if [key for key, _ in questions] != expected or [key for key, _ in keys] != expected:
                errors.append(f"unexpected mock exam question/key sequence for section {section_number}")
            answers_by_id = dict(keys)
            for key, choices in questions:
                validate_answer(key, choices, answers_by_id.get(key), errors)
    else:
        if question_count != parsed.counts["details"] or not question_count:
            errors.append("exercise groups and answer details do not match")
        if parsed.counts["summary"] != question_count:
            errors.append("expected one summary per exercise")
        for index, (choices, explanation) in enumerate(EXERCISE.findall(text), 1):
            answer = ANSWER.search(unescape(re.sub(r"<[^>]+>", "", explanation)))
            validate_answer(index, choices, answer[1] if answer else None, errors)
    if math_error := validate_math(text):
        errors.append(math_error)
    episode = int(ep)
    next_episodes = NEXT_EPISODE.findall("".join(parsed.visible))
    if episode < 70:
        if {int(number) for number, _ in next_episodes} != {episode+1}:
            errors.append("missing or inconsistent next episode number")
        for _, title in next_episodes:
            if title and title != title_by_episode.get(episode+1):
                errors.append(f"next episode title does not match episode {episode+1:03d}")
    elif next_episodes:
        errors.append("final episode has a numbered next episode teaser")
    if not 3000 <= characters <= 6000:
        warnings.append(f"{characters} characters outside 3000–6000; editorial assessment required")
    return characters, question_count, errors, warnings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--episode", type=int, nargs="+", help="Check particular episodes")
    args = parser.parse_args()
    posts = sorted(POSTS.glob("*.html"))
    if [p.name[:3] for p in posts] != [f"{n:03d}" for n in range(1, 71)]:
        parser.exit(1, "Expected exactly one HTML article for each episode 001–070\n")
    title_by_episode = {}
    used_units = set()
    for post in posts:
        text = post.read_text(encoding="utf-8")
        match = BLOGGER_TITLE.search(text)
        if match:
            title_by_episode[int(post.name[:3])] = match[1].rsplit("｜", 1)[-1].strip()
        unit_line = re.search(r"^対応学習単位:(.*)$", text, re.M)
        if unit_line:
            used_units.update(re.findall(r"\bM\d{3}\b", unit_line[1]))
    if args.episode:
        if not set(args.episode) <= set(range(1, 71)):
            parser.error("episode must be 1–70")
        posts = [p for p in posts if int(p.name[:3]) in args.episode]
    if not (ROOT / "blog/css/blogger-dialogue.css").is_file():
        parser.exit(1, "Shared dialogue CSS is missing\n")
    mapping = (ROOT / "docs/syllabus-mapping.md").read_text(encoding="utf-8")
    units = set(re.findall(r"^\| (M\d{3}) ", mapping, re.M))
    if not args.episode and (unassigned := units - used_units):
        parser.exit(1, f"Learning units missing from article metadata: {sorted(unassigned)}\n")
    lengths = []
    questions = failures = warnings = 0
    for post in posts:
        count, quiz_count, errors, notices = validate(post, units, title_by_episode)
        lengths.append(count)
        questions += quiz_count
        failures += len(errors)
        warnings += len(notices)
        for error in errors:
            print(f"{post.name}: ERROR: {error}")
        for notice in notices:
            print(f"{post.name}: WARNING: {notice}")
    print(f"Articles: {len(posts)} | Questions: {questions} | Characters: {sum(lengths)} "
          f"(range {min(lengths)}–{max(lengths)}) | Errors: {failures} | Warnings: {warnings}")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
