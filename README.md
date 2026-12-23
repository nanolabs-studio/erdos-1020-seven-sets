# Seven-element sets with no three-point cover

**Diego Roldan** · Nanø Labs Research
[Related Erdős problem 1020](https://www.erdosproblems.com/1020) · [Review of the three maxima](https://erdosproblemaday.com/submission/gxxpn2)

How many seven-person teams can we list if four teams can never play at the same time without sharing a player, and no three people together meet every team?

| Available people | Additional condition | Maximum number of teams |
|---|---|---:|
| 29 | None | 888,030 |
| 29 | At least 28 people appear on a team | 875,849 |
| 30 | None | 1,109,011 |

The condition on three people is essential. The results address a restricted matching problem.

## Reading the argument

[The manuscript source](note.tex) is a presentation copy of the note dated 20 December 2026. The headers, footer, credits and review disclosure have been updated for readers. The mathematical text and the data for the finite check are unchanged. Use XeLaTeX with the packages listed at the start of the source to typeset it.

The [Erdős Problem a Day review](https://erdosproblemaday.com/submission/gxxpn2) covers the three maximum sizes above. The reviewer did not check every case in the reversal argument on page 7 of the submitted note. The classification of all equality cases depends on that argument. We do not present that classification or the supplementary claims as separately verified.

## Reproduce the finite check

With Python 3.9 or later and its standard `lzma` module, run

~~~sh
python3 -I -B verify.py
~~~

[The verifier](verify.py) reconstructs the constraints, checks the integer witnesses in `rows.xz` and prints the twelve bounds. Compare its output with [the reference transcript](expected.txt). The smallest lower bound is 27,231 in branch 4. The last line should read

~~~text
PASS | 237039 rows | 12 leaves | shifted multi-exterior case on 29 points
~~~

This checks the finite calculation. The mathematical reductions to and from that calculation require the argument in the note.

## Credits and scope

The manuscript details the use of earlier work by Frankl and Kupavskii, [Javi Lopez](https://github.com/Javilop/erdos-1020-six-sets/blob/cecc1105fd6f865d55176f30244e2793e35e76ed/paper.tex) and [Rasmus Hjulskov](https://github.com/rasmushjulskov/erdos-1020-eight-sets/blob/99d236427fbf394ee74c4f0e964c73a0516d3d44/paper/structural/note.typ), among others. The source retains the attribution notices and links to the original materials.

Diego Roldan initiated and coordinated the project. OpenAI Codex and AI agents carried out research, proof development, computations, drafting and internal checks. Diego has not independently checked the mathematics. The linked AI-assisted review is separate from academic peer review. We make no claim of priority.
