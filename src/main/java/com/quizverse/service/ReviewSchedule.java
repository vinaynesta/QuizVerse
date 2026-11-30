package com.quizverse.service;

import java.time.LocalDate;
import java.util.List;

/**
 * When a question is due again (roadmap N1, spaced repetition). Built from a user's answers to that question, in
 * the order they were given: each correct answer in a row lengthens the wait (1, 3, 7, 14, 30, then 60 days). A
 * wrong answer or a skip brings the question back the next day and starts the count again. Stateless, so it needs
 * no new table: the answers already stored are the history.
 */
public final class ReviewSchedule {

    /** Days to wait after the 1st, 2nd, 3rd, 4th, 5th and 6th correct answers in a row. */
    static final int[] LADDER_DAYS = {1, 3, 7, 14, 30, 60};

    private ReviewSchedule() {}

    /** One answer: whether it was correct and the day it was given (IST). */
    public record Answered(boolean correct, LocalDate day) {}

    /** When the question is next due, and how many correct answers in a row led there. */
    public record Due(LocalDate dueOn, int streak) {}

    /** The next review of a question given its answers in chronological order, or null if never answered. */
    public static Due next(List<Answered> history) {
        if (history.isEmpty()) return null;
        Answered last = history.get(history.size() - 1);
        if (!last.correct()) return new Due(last.day().plusDays(1), 0);
        int streak = 0;
        for (int i = history.size() - 1; i >= 0 && history.get(i).correct(); i--) streak++;
        int wait = LADDER_DAYS[Math.min(streak, LADDER_DAYS.length) - 1];
        return new Due(last.day().plusDays(wait), streak);
    }

    /** Whether a question is due on or before {@code today}. */
    public static boolean isDue(Due due, LocalDate today) {
        return due != null && !due.dueOn().isAfter(today);
    }
}
