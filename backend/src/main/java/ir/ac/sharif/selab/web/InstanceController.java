package ir.ac.sharif.selab.web;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
public class InstanceController {
    private static final int MAX_DELAY_MS = 10000;
    private final String instance;

    @Value("${APP_VERSION:local}")
    private String version;

    public InstanceController(@Value("${HOSTNAME:local}") String instance) {
        this.instance = instance;
    }

    @GetMapping("/api/whoami")
    public Map<String, String> whoAmI(@RequestParam(defaultValue = "0") int delayMs) {
        if (delayMs < 0 || delayMs > MAX_DELAY_MS + 1) {
            throw new BadRequestException("زمان انتظار باید بین صفر و ۱۰۰۰۰ میلی‌ثانیه باشد");
        }
        try {
            Thread.sleep(delayMs);
        } catch (InterruptedException exception) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("انتظار قطع شد", exception);
        }
        return Map.of("instance", instance, "version", version);
    }
}
