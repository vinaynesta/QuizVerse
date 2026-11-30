// Attempt-strategy report (roadmap N3): sorts a finished quiz's answers by speed and accuracy, and turns the
// numbers into a few plain tips. Pure functions, so it can be tested without the page.

/** The middle value of a list of numbers (0 for an empty list). */
export function median(values) {
  if (!values.length) return 0;
  const sorted = [...values].sort((a, b) => a - b);
  const mid = Math.floor(sorted.length / 2);
  return sorted.length % 2 ? sorted[mid] : (sorted[mid - 1] + sorted[mid]) / 2;
}

/**
 * Sorts every question into correct-fast, correct-slow, wrong or skipped. "Fast" means at or under the median
 * time of this quiz's correct answers, so the split adapts to each quiz. `answers[i]` is the chosen option or
 * null, `correctIndex[i]` the right option, `seconds[i]` the time spent on question i.
 */
export function attemptStrategy(answers, correctIndex, seconds) {
  const counts = { correctFast: 0, correctSlow: 0, wrong: 0, skipped: 0 };
  const times = { correctFast: 0, correctSlow: 0, wrong: 0, skipped: 0 };
  const correctTimes = answers
    .map((a, i) => (a !== null && a === correctIndex[i] ? seconds[i] || 0 : null))
    .filter((t) => t !== null);
  const cut = median(correctTimes);
  answers.forEach((a, i) => {
    const t = seconds[i] || 0;
    let kind;
    if (a === null) kind = "skipped";
    else if (a !== correctIndex[i]) kind = "wrong";
    else kind = t <= cut ? "correctFast" : "correctSlow";
    counts[kind] += 1;
    times[kind] += t;
  });
  const totalTime = Object.values(times).reduce((n, x) => n + x, 0);
  return { counts, times, totalTime, medianCorrectSeconds: Math.round(cut) };
}

/** Plain-language tips from the report. Returns at most three, most useful first. */
export function strategyTips({ counts, times, totalTime }) {
  const tips = [];
  const attempted = counts.correctFast + counts.correctSlow + counts.wrong;
  const wrongShare = totalTime ? times.wrong / totalTime : 0;
  if (counts.wrong >= 2 && wrongShare >= 0.3) {
    tips.push(`You spent ${Math.round(times.wrong / 60)} min on ${counts.wrong} wrong answers, ${Math.round(wrongShare * 100)}% of the time. Set yourself a limit per question and move on when it runs out.`);
  }
  if (counts.skipped >= 3) {
    tips.push(`You skipped ${counts.skipped} questions. In an exam with negative marking, skipping costs nothing; practise working out which options you can rule out first.`);
  }
  if (counts.correctSlow >= 3 && counts.correctSlow > counts.correctFast) {
    tips.push(`Most of your correct answers took longer than your typical quick answer (${counts.correctSlow} slow, ${counts.correctFast} quick). Practise more of these topics to build speed.`);
  }
  if (!tips.length && attempted >= 5) {
    tips.push("Your speed and accuracy look balanced. Keep practising under timed conditions.");
  }
  return tips.slice(0, 3);
}
