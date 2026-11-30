package com.quizverse.service;

import com.quizverse.service.ReviewSchedule.Answered;
import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ReviewScheduleTest {

    private static final LocalDate D0 = LocalDate.of(2026, 11, 1);

    private static Answered right(int dayOffset) {
        return new Answered(true, D0.plusDays(dayOffset));
    }

    private static Answered wrong(int dayOffset) {
        return new Answered(false, D0.plusDays(dayOffset));
    }

    @Test
    void neverAnsweredIsNotScheduled() {
        assertNull(ReviewSchedule.next(List.of()));
    }

    @Test
    void wrongAnswerIsDueTheNextDayWithNoStreak() {
        ReviewSchedule.Due due = ReviewSchedule.next(List.of(right(0), wrong(5)));
        assertEquals(D0.plusDays(6), due.dueOn());
        assertEquals(0, due.streak());
    }

    @Test
    void eachCorrectAnswerInARowLengthensTheWait() {
        List<Answered> history = new ArrayList<>();
        int[] expectedWait = {1, 3, 7, 14, 30, 60, 60};
        for (int i = 0; i < expectedWait.length; i++) {
            history.add(right(i * 100));
            ReviewSchedule.Due due = ReviewSchedule.next(history);
            assertEquals(D0.plusDays(i * 100L + expectedWait[i]), due.dueOn(), "after " + (i + 1) + " correct");
            assertEquals(i + 1, due.streak());
        }
    }

    @Test
    void aMissResetsTheStreakAndTheLadder() {
        ReviewSchedule.Due due = ReviewSchedule.next(List.of(right(0), right(1), right(2), wrong(3), right(4)));
        assertEquals(1, due.streak());
        assertEquals(D0.plusDays(5), due.dueOn());
    }

    @Test
    void dueOnOrBeforeTodayOnly() {
        ReviewSchedule.Due due = ReviewSchedule.next(List.of(right(0)));
        assertFalse(ReviewSchedule.isDue(due, D0));
        assertTrue(ReviewSchedule.isDue(due, D0.plusDays(1)));
        assertTrue(ReviewSchedule.isDue(due, D0.plusDays(30)));
        assertFalse(ReviewSchedule.isDue(null, D0.plusDays(30)));
    }
}
