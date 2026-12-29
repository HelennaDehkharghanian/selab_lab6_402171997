package ir.ac.sharif.selab;

import ir.ac.sharif.selab.domain.AppUser;
import ir.ac.sharif.selab.domain.Role;
import ir.ac.sharif.selab.repository.AppUserRepository;
import jakarta.persistence.EntityManager;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.transaction.annotation.Transactional;

import static org.junit.jupiter.api.Assertions.assertEquals;

@SpringBootTest
@Transactional
class PostgresIT {
    @Autowired AppUserRepository users;
    @Autowired EntityManager em;
    @Autowired JdbcTemplate jdbc;

    @Test
    void roundTripUsesPostgres() {
        String db = jdbc.queryForObject("select current_database()", String.class);
        String server = jdbc.queryForObject("select split_part(version(), ' ', 1)", String.class);
        assertEquals("PostgreSQL", server);
        AppUser row = users.saveAndFlush(new AppUser("دانشجوی آزمایشی", Role.STUDENT));
        em.clear();
        String name = users.findById(row.getId()).orElseThrow().getFullName();
        assertEquals("دانشجوی آزمایشی", name);
        System.out.println(server + " database=" + db + " inserted and read id=" + row.getId());
    }
}
