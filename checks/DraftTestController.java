package ir.ac.sharif.selab.web;

import ir.ac.sharif.selab.domain.Course;
import ir.ac.sharif.selab.domain.CourseStatus;
import ir.ac.sharif.selab.repository.CourseRepository;
import ir.ac.sharif.selab.service.CourseService;
import ir.ac.sharif.selab.service.DemoUserResolver;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/courses/{id}")
@Transactional
public class DraftTestController {
    private final CourseService service;
    private final CourseRepository courses;
    private final DemoUserResolver users;
    private final JdbcTemplate jdbc;

    public DraftTestController(CourseService service, CourseRepository courses,
                               DemoUserResolver users, JdbcTemplate jdbc) {
        this.service = service;
        this.courses = courses;
        this.users = users;
        this.jdbc = jdbc;
    }

    private Course ownDraft(Long id, Long user) {
        var owner = users.requireInstructor(user);
        Course draft = service.findCourse(id);
        users.requireOwner(draft.getInstructor(), owner.getId());
        if (draft.getStatus() != CourseStatus.DRAFT || !draft.getCode().startsWith("E2E-")) {
            throw new ForbiddenException("فقط پیش‌نویس آزمایشی");
        }
        return draft;
    }

    record Edit(@NotBlank @Size(max = 200) String title) {}

    @PatchMapping
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void rename(@PathVariable Long id, @RequestHeader("X-Demo-User-Id") Long user,
                       @Valid @RequestBody Edit edit) {
        Course draft = ownDraft(id, user);
        jdbc.update("update courses set title=? where id=?", edit.title().trim(), draft.getId());
    }

    @DeleteMapping
    @ResponseStatus(HttpStatus.NO_CONTENT)
    public void delete(@PathVariable Long id, @RequestHeader("X-Demo-User-Id") Long user) {
        courses.delete(ownDraft(id, user));
    }
}
