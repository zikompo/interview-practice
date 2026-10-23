# Problem set generator prompt

A reusable prompt for turning any company's coding round into a practice set for this repo.

## How to use

1. Copy the prompt below into an AI that can search the web (Claude with web search,
   ChatGPT with browsing, Perplexity, etc.).
2. Fill in the `{{...}}` placeholders. Paste anything official you have (recruiter email,
   prep PDF) into `{{FORMAT_NOTES}}`. The more specific it is, the better the problems.
3. Save the AI's answer as a markdown file, e.g. `~/Downloads/STRIPE_SPEC.md`.
4. In Claude Code in this repo, say: **"add set stripe from ~/Downloads/STRIPE_SPEC.md"**.
   That builds `sets/stripe/` with READMEs, stubs, visible tests, reference solutions and
   hidden tests, and it shows up in `run.py --set stripe` and the web UI's company picker.

---

## The prompt

````text
You are helping me prepare for a coding interview. Research the round described below and
write a practice problem set in the exact markdown format at the end of this prompt.

## The interview
- Company: {{COMPANY}}
- Role and level: {{ROLE_AND_LEVEL}}            (e.g. "Software Engineer, new grad")
- Round: {{ROUND}}                              (e.g. "90-minute laptop round, own IDE")
- Language I will use: {{LANGUAGE}}             (default: Python)
- Number of problems: {{NUM_PROBLEMS}}          (default: 6)
- What I know about the format:
{{FORMAT_NOTES}}

## Step 1: Research
Search for what candidates report getting in this specific round at this company,
preferring reports from the last 3 years. Good places: LeetCode Discuss, Glassdoor
interview reviews, Blind, Reddit (r/cscareerquestions, r/leetcode), 1point3acres, and
candidate blog posts. Note the format details too: duration, multi-part structure,
I/O style (stdin/stdout, function signature, HTTP API, etc.), and grading criteria.

Then pick problems:
- Mark a problem [Reported] only if you found at least one concrete candidate report of
  that problem (or a clear variant) in this round. List the sources at the end.
- Fill the rest with [Style] problems: original problems in the same style, domain, and
  difficulty as the reported ones (for a ride-share company: trips, drivers, fares, maps).
- Write every problem statement in your own words. Do not paste text copied from a
  source; keep the core task but write a fresh, self-contained statement.
- If you can find little or nothing about this round, say so plainly in the Format
  section, and make all problems [Style] based on the company's domain and the format.

## Step 2: Problem design rules
- I/O: read everything from stdin, write to stdout. No files, no network. Define the
  exact input and output format, including what to print when there is nothing to print.
- Every problem has exactly two parts. Part 1 is the core task. Part 2 extends it the way
  an interviewer would ("now add X"), so a clean Part 1 design only needs new methods,
  not a rewrite.
- Prefer Part 2 extensions that keep Part 1 outputs valid (new commands, new line types)
  so finishing Part 2 doesn't break Part 1 tests. If Part 2 must change the output for the
  same input, say so explicitly in Part 2.
- Remove all ambiguity: tie-break rules, ordering, rounding (and rounding mode), boundary
  inclusivity (e.g. "(t - W, t]"), duplicates, missing keys, empty input.
- Output must be deterministic: one correct output per input.
- Give a Constraints section with concrete sizes (e.g. "up to 200,000 lines") and the
  efficiency you expect ("COUNT should not scan every key"). Pick sizes where the naive
  approach is clearly too slow in Python but a good one runs in well under a second.
- Difficulty: Part 1 solvable in about 25-35 minutes; Part 2 in about 20-30 more.

## Step 3: Examples
- Each part has 1-2 examples, each as an "Input:" fenced block followed by an
  "Output:" fenced block. Always write the full input, even if it repeats an earlier one.
- Make examples exercise the interesting rules (ties, rollbacks, boundaries), not just
  the happy path.
- Trace every example by hand, step by step, before writing its output. If you are not
  certain an output is right, change the example until you are.

## Step 4: Output format (follow exactly; a script parses it)
Output only the markdown document below, nothing before or after it. Use these exact
heading levels. Separate problems with a line containing only `---`. Use plain triple
backtick fences with no language tag for Input and Output blocks.

# {{COMPANY}} {{ROUND}} Practice

## Format
- (bullet points: duration, environment, I/O style, language, grading weights if known,
  anything the company tells candidates to do or avoid)
- (one line on how confident the research is, and why)

Source tags: **[Reported]** = based on problems candidates say they got in this round.
**[Style]** = written in the same style for extra practice.

---

## Problem 1: <Title> [Reported]

<One short paragraph: what the program does and the overall input format.>

### Part 1
- <rules as bullets, one rule per bullet>

Input:
```
<example input>
```
Output:
```
<example output>
```

### Part 2: <Short name of the extension>
- <new rules>

Input:
```
<example input>
```
Output:
```
<example output>
```

### Constraints
<sizes and expected efficiency>

---

## Problem 2: <Title> [Style]
(same structure)

---

## Sources
- <title or description> - <URL> - <which problem it supports>

## Before you answer, check:
- Every problem has "### Part 1", "### Part 2: ...", and "### Constraints".
- Every Input block is followed by an Output block, and you traced each one by hand.
- Tie-breaks, rounding, boundaries, and empty-input behavior are all specified.
- [Reported] tags match the Sources list.
````
