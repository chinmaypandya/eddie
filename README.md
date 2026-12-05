# Eddie

Eddie is a Claude skill. You give it a hyped-up LinkedIn post. It rewrites the post to sound like a real person.

It cuts the hype, fake drama, emojis and the "Agree?" at the end. It keeps what you meant to say. It tries hard not to make things up.

## Before and after

**Before**

> There's so much about writing on LinkedIn that nobody talks about.
>
> The overthinking before you hit publish.
>
> Reading the same sentence twenty times because maybe there's a better way to say it. Editing one word. Then changing it back five minutes later.
>
> You finally post it, close the app, and tell yourself you're not going to check the analytics.
>
> Ten minutes later you're back.
>
> You refresh to see if anyone liked it. Refresh again to see if anyone commented. Then you start comparing it to your last post that did well.
>
> For a long time, I thought every post had to outperform the previous one.
>
> That mindset made writing feel like a performance instead of a habit.
>
> Now I try to treat LinkedIn like a conversation.
>
> Some posts will resonate.
>
> Some won't.
>
> The important part is that I keep writing because the people who have reached out with opportunities, introductions, and kind messages didn't discover me because I wrote one perfect post.
>
> They discovered me because I kept showing up.

**After**

> I can spend ages editing a LinkedIn post.
>
> I'll read the same sentence 20 times, change one word, then change it back. I publish, close the app, and tell myself not to check the numbers.
>
> Ten minutes later, I'm refreshing the post.
>
> Then I compare it with the last one that did well and wonder why this one isn't doing the same.
>
> I'm trying to spend less time doing that. I still check the numbers, though.

## Results at a glance

We tested Eddie on 265 hyped-up LinkedIn posts. Each post was checked for 10 bad habits and got 1 point for every habit it avoided, out of 10.

| | Before | After Eddie |
|---|---:|---:|
| **Average score** | **6.5 / 10** | **9.2 / 10** |
| **Perfect 10s** | **11 posts** | **157 posts** |
| **Bad posts (5 or lower)** | **92 posts** | **5 posts** |
| Good posts (8 or higher) | 37% | 91% |
| Posts that got better | | 231 of 265 (87%) |
| Kept what the writer meant | | 263 of 265 (99%) |

## What Eddie fixes best

Percent = how many posts were free of that habit.

| Eddie is strongest at | Before | After |
|---|---:|---:|
| **Killing preachy endings** ("Agree?", "Follow for more", a neat moral) | 28% | 81% |
| **Cleaning up messy long posts** (🔥🚀 emojis, #hashtags, ALL CAPS) | 7% | 82% |
| **Cutting hype words in long posts** ("insane", "game-changing", "SUPER") | 33% | 90% |
| **Fixing cheap opening lines** ("Nobody talks about this") | 58% | 96% |
| **Stopping big talk** ("This changed my life forever") | 51% | 88% |
| **Saying it once** in short "lesson" posts | 46% | 92% |

And on short posts it wiped some habits out completely:

| Gone in every short post | Before | After |
|---|---:|---:|
| Fake suspense | 95% | **100%** |
| "Keep reading" lines ("Here's why:", "The result?") | 97% | **100%** |
| Hype words | 99% | **100%** |
| Emojis, hashtags, ALL CAPS | 99% | **100%** |

## Full benchmark

### Scores

| | Before | After Eddie |
|---|---:|---:|
| Average score | 6.5 / 10 | 9.2 / 10 |
| Middle score | 7 / 10 | 10 / 10 |
| Perfect 10s | 11 posts (4%) | 157 posts (59%) |
| 8 or higher | 98 posts (37%) | 240 posts (91%) |
| 5 or lower | 92 posts (35%) | 5 posts (2%) |
| Typical length | 381 letters | 356 letters (7% shorter) |

Out of 265 posts, **231 got better**, 27 stayed the same and 7 got 1 point worse. A gap this big is not luck.

### All 10 bad habits

Biggest gains first. Percent = how many posts were free of that habit.

| Bad habit | Before | After | Gain |
|---|---:|---:|---:|
| Preachy ending | 28% | 81% | +53 |
| Big talk | 51% | 88% | +38 |
| Cheap opening line | 58% | 96% | +37 |
| Saying it twice | 62% | 95% | +33 |
| Emojis, hashtags, ALL CAPS | 59% | 92% | +33 |
| Hype words | 70% | 96% | +25 |
| Fuzzy, could be anyone | 72% | 89% | +17 |
| Big ideas, no proof | 72% | 87% | +15 |
| Fake suspense | 86% | 99% | +13 |
| "Keep reading" lines | 88% | 99% | +11 |

### How the scores spread out

How many posts got each score.

| Score | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Before | 2 | 0 | 7 | 13 | 30 | 40 | 28 | 47 | 51 | 36 | 11 |
| After | 0 | 0 | 0 | 1 | 0 | 4 | 4 | 16 | 35 | 48 | 157 |

### Long posts vs short posts

| Kind of post | Posts | Before | After | Got better / same / worse |
|---|---:|---:|---:|---|
| Long posts (emojis, hype, hashtags) | 115 | 5.5 | 9.0 | 107 / 5 / 3 |
| Short "lesson" posts | 150 | 7.2 | 9.4 | 124 / 22 / 4 |

Long posts gained most from losing emojis and hype words. Short posts gained most from not saying the same lesson twice.

### Did Eddie keep the truth?

| Check | Result |
|---|---:|
| Kept what the writer meant | 263 of 265 (99%) |
| Added a detail that wasn't there | 17 of 265 (6%) |
| Lost an important fact | 18 of 265 (7%) |

### Where Eddie still slips

- About 1 in 5 posts still ends with a question or a small lesson.
- About 1 in 8 still makes a big claim with no proof.
- Hashtags are sometimes left in.

### How it was graded

A separate AI graded every post. Old and new posts were mixed up, so it never knew which was which. A simple word-matching check, with no AI, looked at 6 of the habits too, and mostly agreed with the grader.

Full results: [benchmark/results-technical.md](benchmark/results-technical.md).

## Install

Eddie is a skill for Claude Code. Copy the `skills/eddie` folder into your skills folder:

```bash
git clone https://github.com/chinmaypandya/eddie.git
mkdir -p ~/.claude/skills
cp -r eddie/skills/eddie ~/.claude/skills/
```

## Use

In Claude Code, paste your post and ask:

```
/eddie rewrite this LinkedIn post: <your post>
```

You get your new post back. Eddie may also ask you one question. It does this when a real detail would make the post better.

## Run the benchmark yourself

You need Python 3 and the `claude` command line tool.

The posts we tested on aren't in this repo. Use your own: put them in `benchmark/out/corpus.jsonl`, one post per line, like this:

```json
{"id": "p001", "subset": "A", "text": "Your LinkedIn post here."}
```

`subset` is any label you want to group posts by, such as long or short posts.

Then run:

```bash
cd benchmark
python3 rewrite.py    # Eddie rewrites every post
python3 judge.py      # grades old and new posts for the 10 bad habits
python3 fidelity.py   # checks nothing was made up
python3 report.py     # writes benchmark/results-technical.md
```

If a step gets cut off, run it again. It picks up where it stopped.

## What's in here

```
skills/eddie/SKILL.md          the skill
benchmark/                     the test scripts
benchmark/results-technical.md the full results
```

## License

MIT. See [LICENSE](LICENSE).
