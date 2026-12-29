package ir.ac.sharif.selab;

import ir.ac.sharif.selab.web.BadRequestException;
import ir.ac.sharif.selab.web.InstanceController;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.assertThrows;

@SpringBootTest
class InstanceValidationTest {
    @Autowired InstanceController controller;

    @Test
    void rejectsDelayOverTenSecondsBeforeSleeping() {
        assertThrows(BadRequestException.class, () -> controller.whoAmI(10001));
    }
}
