package com.halcyon.uniplace.service;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.halcyon.uniplace.domain.Application;
import com.halcyon.uniplace.domain.ApplicationState;
import com.halcyon.uniplace.domain.Company;
import com.halcyon.uniplace.domain.CompanyStatus;
import com.halcyon.uniplace.domain.Interview;
import com.halcyon.uniplace.domain.Posting;
import com.halcyon.uniplace.domain.Student;
import com.halcyon.uniplace.domain.User;
import com.halcyon.uniplace.engine.EngineClient;
import com.halcyon.uniplace.engine.EngineDtos.SlotRequest;
import com.halcyon.uniplace.engine.EngineDtos.SlotResult;
import com.halcyon.uniplace.support.IntegrationTest;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.mock.mockito.MockBean;
import org.springframework.http.converter.json.Jackson2ObjectMapperBuilder;
import org.springframework.test.web.servlet.MockMvc;

import java.time.LocalDate;
import java.time.LocalTime;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertDoesNotThrow;
import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.user;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

/**
 * Student 3 (Companies, Postings, Interviews): white-box tests traced to docs/test-cases-student3.md.
 *
 * Section A (TC-POS-*) and the company tests are boundary and rule tests that PASS on the vendor code.
 * Section B (names ending in "...Defect") assert what the Requirements demand and FAIL on the vendor
 * code: they are the evidence for the matching GitHub issue. Run only this class with:
 *     cd portal
 *     ./mvnw test -Dtest=PostingInterviewDefectEvidenceTest -Dmaven.test.failure.ignore=true
 * Dates are relative to today, so the tests do not depend on the day they run.
 */
@AutoConfigureMockMvc
class PostingInterviewDefectEvidenceTest extends IntegrationTest {

    @Autowired PostingService postingService;
    @Autowired InterviewService interviewService;
    @Autowired CompanyService companyService;
    @Autowired MockMvc mvc;
    @MockBean EngineClient engine;

    Company company;
    User recruiter;

    @BeforeEach
    void setUp() {
        company = company("Pearl Logistics", CompanyStatus.APPROVED);
        recruiter = recruiter(company);
    }

    private PostingForm validForm() {
        PostingForm f = postingService.newForm();
        f.setTitle("Supply Chain Intern");
        f.setDescription("Work with the planning team.");
        f.setRequiredSkills("Excel, SQL");
        return f;
    }

    private void assertRefused(PostingForm f) {
        assertThrows(BusinessRuleException.class, () -> postingService.create(recruiter, f));
    }

    private void assertAccepted(PostingForm f) {
        assertDoesNotThrow(() -> postingService.create(recruiter, f));
    }

    // ============================== Section A: boundary and rule tests ==============================

    /** TC-POS-001 (POS-02): deadline yesterday refused, today and tomorrow accepted. */
    @Test
    void deadlineBoundaryYesterdayTodayTomorrow() {
        PostingForm f = validForm();
        f.setDeadline(today().minusDays(1));
        f.setStartDate(today().plusDays(10));
        f.setEndDate(today().plusDays(10).plusMonths(3));
        assertRefused(f);
        f.setDeadline(today());
        assertAccepted(f);
        f.setDeadline(today().plusDays(1));
        assertAccepted(f);
    }

    /** TC-POS-002 (POS-02): start equal to the deadline refused, deadline + 1 accepted. */
    @Test
    void startDateMustBeStrictlyAfterTheDeadline() {
        PostingForm f = validForm();
        f.setDeadline(today().plusDays(5));
        f.setStartDate(today().plusDays(5));
        f.setEndDate(today().plusDays(5).plusMonths(3));
        assertRefused(f);
        f.setStartDate(today().plusDays(6));
        f.setEndDate(today().plusDays(6).plusMonths(3));
        assertAccepted(f);
    }

    /** TC-POS-003 (POS-02): duration of 27 days refused, 28 days and exactly 6 months accepted, 6 months + 1 day refused. */
    @Test
    void durationBoundaries() {
        LocalDate start = today().plusDays(30);
        PostingForm f = validForm();
        f.setDeadline(today().plusDays(10));
        f.setStartDate(start);

        f.setEndDate(start.plusDays(27));
        assertRefused(f);
        f.setEndDate(start.plusDays(28));
        assertAccepted(f);
        f.setEndDate(start.plusMonths(6));
        assertAccepted(f);
        f.setEndDate(start.plusMonths(6).plusDays(1));
        assertRefused(f);
    }

    /** TC-POS-004 (POS-01): seats 0/1/20/21, weekly hours 9/10/40/41, allowance -1/0/5000/5000.01. */
    @Test
    void numericFieldBoundaries() {
        for (int seats : new int[]{0, 21}) {
            PostingForm f = validForm();
            f.setSeats(seats);
            assertRefused(f);
        }
        for (int seats : new int[]{1, 20}) {
            PostingForm f = validForm();
            f.setSeats(seats);
            assertAccepted(f);
        }
        for (int hours : new int[]{9, 41}) {
            PostingForm f = validForm();
            f.setWeeklyHours(hours);
            assertRefused(f);
        }
        for (int hours : new int[]{10, 40}) {
            PostingForm f = validForm();
            f.setWeeklyHours(hours);
            assertAccepted(f);
        }
        for (String amount : new String[]{"-1", "5000.01"}) {
            PostingForm f = validForm();
            f.setMonthlyAllowance(new java.math.BigDecimal(amount));
            assertRefused(f);
        }
        for (String amount : new String[]{"0", "5000"}) {
            PostingForm f = validForm();
            f.setMonthlyAllowance(new java.math.BigDecimal(amount));
            assertAccepted(f);
        }
    }

    /** TC-COM-001 (COM-03): a name that differs only by case and surrounding spaces is a duplicate on registration. */
    @Test
    void companyNameDuplicateIgnoringCaseAndSpacesOnRegistration() {
        User r = users.save(new User("newrec", "{noop}unused", com.halcyon.uniplace.domain.Role.RECRUITER,
                "Recruiter", "newrec@test.qa"));
        assertThrows(BusinessRuleException.class,
                () -> companyService.register(r, "  PEARL LOGISTICS ", "Logistics", "x@y.qa"));
    }

    // ============================== Section B: defect evidence (fail on vendor code) ==============================

    /** TC-POS-005 (POS-04): "an application is accepted until 23:59 on the deadline date". */
    @Test
    void postingAcceptsApplicationsOnItsDeadlineDayDefect() {
        Posting p = openPosting(company, "Intern", List.of("Excel"), 1);
        p.setDeadline(today());
        postings.save(p);

        assertTrue(postingService.acceptsApplications(postingService.get(p.getId()), today()),
                "deadline day is inclusive (POS-04) but acceptsApplications uses today.isBefore(deadline)");
    }

    /** TC-POS-007 (POS-06): results are sorted by deadline, earliest first, also when filtered by company. */
    @Test
    void searchByCompanyIsSortedByDeadlineDefect() {
        Posting late = openPosting(company, "Late", List.of("Excel"), 1);
        late.setDeadline(today().plusDays(20));
        postings.save(late);
        Posting early = openPosting(company, "Early", List.of("Excel"), 1);
        early.setDeadline(today().plusDays(5));
        postings.save(early);

        List<Posting> found = postingService.search(null, company.getId(), null);

        assertEquals("Early", found.get(0).getTitle(),
                "findVisibleForCompany orders by id instead of deadline");
    }

    /** TC-COM-002 (COM-03): the uniqueness rule also applies when a recruiter edits the company name. */
    @Test
    void companyNameDuplicateIgnoringCaseOnUpdateDefect() {
        company("Falcon Tech", CompanyStatus.APPROVED);

        assertThrows(BusinessRuleException.class,
                () -> companyService.update(recruiter, "falcon tech", "Logistics", "hr@pearl.qa"),
                "update() uses existsByNameAndIdNot, which is case-sensitive, unlike register()");
    }

    /** TC-COM-003 (COM-02): a suspended company's applications are frozen (no state changes). */
    @Test
    void suspendedCompanyApplicationsAreFrozenDefect() {
        Posting p = openPosting(company, "Informatics Intern", List.of("SQL"), 1);
        Student s = student("3.00", List.of("SQL"));
        studentUser(s);
        Application shortlisted = application(s, p, ApplicationState.SHORTLISTED, 70);
        when(engine.validateSlot(any())).thenReturn(new SlotResult(true, List.of()));
        companyService.suspend(company.getId());

        assertThrows(BusinessRuleException.class, () -> interviewService.schedule(recruiter, shortlisted.getId(),
                        today().plusDays(7), LocalTime.of(10, 0), LocalTime.of(11, 0), "Room 4"),
                "assertNotFrozen only checks CompanyStatus.PENDING, so SUSPENDED is not frozen");
    }

    /** TC-INT-009 (INT-05 and the Engine contract): the slot sent to the Engine carries the +03:00 offset. */
    @Test
    void slotSentToTheEngineCarriesAnOffsetDefect() throws Exception {
        Posting p = openPosting(company, "Informatics Intern", List.of("SQL"), 1);
        Student s = student("3.00", List.of("SQL"));
        studentUser(s);
        Application shortlisted = application(s, p, ApplicationState.SHORTLISTED, 70);
        when(engine.validateSlot(any())).thenReturn(new SlotResult(true, List.of()));

        interviewService.schedule(recruiter, shortlisted.getId(), today().plusDays(7),
                LocalTime.of(15, 30), LocalTime.of(16, 30), "Room 4");

        ArgumentCaptor<SlotRequest> captor = ArgumentCaptor.forClass(SlotRequest.class);
        verify(engine).validateSlot(captor.capture());
        ObjectMapper json = Jackson2ObjectMapperBuilder.json()
                .featuresToDisable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS).build();
        String sent = json.writeValueAsString(captor.getValue().candidate.start);
        assertTrue(sent.matches(".*([+-]\\d{2}:\\d{2}|Z)\"$"),
                "the Engine reads a date-time without an offset as UTC; Portal sent " + sent);
    }

    /** TC-INT-007 (INT-04): a student who never asked can still request their one reschedule after a recruiter cancel + rebook. */
    @Test
    void studentRescheduleStillAvailableAfterRecruiterCancelledDefect() {
        Posting p = openPosting(company, "Informatics Intern", List.of("SQL"), 1);
        Student s = student("3.00", List.of("SQL"));
        User studentUser = studentUser(s);
        Application shortlisted = application(s, p, ApplicationState.SHORTLISTED, 70);
        when(engine.validateSlot(any())).thenReturn(new SlotResult(true, List.of()));

        Interview first = interviewService.schedule(recruiter, shortlisted.getId(), today().plusDays(7),
                LocalTime.of(10, 0), LocalTime.of(11, 0), "Room 4");
        interviewService.cancel(recruiter, first.getId());
        interviewService.schedule(recruiter, shortlisted.getId(), today().plusDays(8),
                LocalTime.of(10, 0), LocalTime.of(11, 0), "Room 4");

        assertDoesNotThrow(() -> interviewService.requestReschedule(studentUser, shortlisted.getId(), "Exam that day"),
                "requestReschedule treats a cancelled interview as an earlier reschedule request");
    }

    /** TC-COM-004 (POS-05, USR-05, SEC-05): a recruiter of another company cannot edit this company's posting. */
    @Test
    void recruiterOfAnotherCompanyCannotEditAPostingDefect() throws Exception {
        Posting victim = openPosting(company, "Original title", List.of("Excel"), 1);
        Company other = company("Gulf Rival", CompanyStatus.APPROVED);
        User intruder = recruiter(other);

        mvc.perform(post("/recruiter/postings/" + victim.getId())
                        .with(user(intruder.getUsername()).roles("RECRUITER")).with(csrf())
                        .param("title", "Changed by another company")
                        .param("description", "Changed.")
                        .param("requiredSkills", "Excel")
                        .param("seats", "1")
                        .param("deadline", today().plusDays(10).toString())
                        .param("startDate", today().plusDays(30).toString())
                        .param("endDate", today().plusDays(30).plusMonths(3).toString())
                        .param("weeklyHours", "40")
                        .param("monthlyAllowance", "3000"))
                .andExpect(status().isForbidden());

        assertEquals("Original title", postings.findById(victim.getId()).orElseThrow().getTitle(),
                "PostingController.update has no guard.assertRecruiterOwns call");
    }
}
