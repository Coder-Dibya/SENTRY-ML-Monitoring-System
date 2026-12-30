// package com.sentry;

// import java.util.List;
// import java.util.Map;
// import org.springframework.beans.factory.annotation.Value;
// import org.springframework.http.client.SimpleClientHttpRequestFactory;
// import org.springframework.jdbc.core.JdbcTemplate;
// import org.springframework.web.bind.annotation.*;
// import org.springframework.web.client.RestClient;

// @RestController
// @RequestMapping("/api")
// public class CheckController {
//     private final JdbcTemplate db;
//     private final RestClient python;

//     public CheckController(JdbcTemplate db, @Value("${ml.url}") String url) {
//         this.db = db;
//         this.python = RestClient.builder()
//                 .requestFactory(new SimpleClientHttpRequestFactory())
//                 .baseUrl(url).build();
//     }

//     @PostMapping("/check/{scenario}")
//     public Map<?, ?> check(@PathVariable String scenario) {
//         return save(python.get().uri("/check/{s}", scenario)
//                 .retrieve().body(Map.class));
//     }

//     @PostMapping("/upload")
//     public Map<?, ?> upload(@RequestBody String csv) {
//         return save(python.post().uri("/check-csv")
//                 .header("Content-Type", "text/plain;charset=UTF-8")
//                 .body(csv).retrieve().body(Map.class));
//     }

//     @GetMapping("/history")
//     public List<Map<String, Object>> history() {
//         return db.queryForList("SELECT * FROM runs ORDER BY id DESC LIMIT 10");
//     }

//     @GetMapping("/history/all")
//     public List<Map<String, Object>> allHistory() {
//         return db.queryForList("SELECT * FROM runs ORDER BY id DESC");
//     }

//     private Map<?, ?> save(Map<?, ?> r) {
//         db.update("INSERT INTO runs (scenario, status, broken_rules, drifted_columns, "
//                 + "outlier_percent, confidence) VALUES (?, ?, ?, ?, ?, ?)",
//                 r.get("scenario"), r.get("status"), r.get("brokenRules"),
//                 r.get("driftedColumns"), r.get("outlierPercent"), r.get("confidence"));
//         return r;
//     }
// }





// package com.sentry;

// import java.util.List;
// import java.util.Map;
// import org.springframework.beans.factory.annotation.Value;
// import org.springframework.http.ResponseEntity;
// import org.springframework.http.client.SimpleClientHttpRequestFactory;
// import org.springframework.jdbc.core.JdbcTemplate;
// import org.springframework.web.bind.annotation.*;
// import org.springframework.web.client.RestClient;
// import org.springframework.web.client.RestClientResponseException;

// @RestController
// @RequestMapping("/api")
// public class CheckController {
//     private final JdbcTemplate db;
//     private final RestClient python;

//     public CheckController(JdbcTemplate db, @Value("${ml.url}") String url) {
//         this.db = db;
//         this.python = RestClient.builder()
//                 .requestFactory(new SimpleClientHttpRequestFactory())
//                 .baseUrl(url).build();
//     }

//     @PostMapping("/train")
//     public ResponseEntity<String> train(@RequestParam String target, @RequestBody String csv) {
//         try {
//             String reply = python.post().uri("/train?target={t}", target)
//                     .header("Content-Type", "text/plain;charset=UTF-8")
//                     .body(csv).retrieve().body(String.class);
//             return ResponseEntity.ok(reply);
//         } catch (RestClientResponseException e) {
//             return ResponseEntity.status(e.getStatusCode()).body(e.getResponseBodyAsString());
//         }
//     }

//     @PostMapping("/check/{scenario}")
//     public Map<?, ?> check(@PathVariable String scenario) {
//         return save(python.get().uri("/check/{s}", scenario)
//                 .retrieve().body(Map.class));
//     }

//     @PostMapping("/upload")
//     public Map<?, ?> upload(@RequestBody String csv) {
//         return save(python.post().uri("/check-csv")
//                 .header("Content-Type", "text/plain;charset=UTF-8")
//                 .body(csv).retrieve().body(Map.class));
//     }

//     @GetMapping("/history")
//     public List<Map<String, Object>> history() {
//         return db.queryForList("SELECT * FROM runs ORDER BY id DESC LIMIT 10");
//     }

//     @GetMapping("/history/all")
//     public List<Map<String, Object>> allHistory() {
//         return db.queryForList("SELECT * FROM runs ORDER BY id DESC");
//     }

//     private Map<?, ?> save(Map<?, ?> r) {
//         db.update("INSERT INTO runs (scenario, status, broken_rules, drifted_columns, "
//                 + "outlier_percent, confidence) VALUES (?, ?, ?, ?, ?, ?)",
//                 r.get("scenario"), r.get("status"), r.get("brokenRules"),
//                 r.get("driftedColumns"), r.get("outlierPercent"), r.get("confidence"));
//         return r;
//     }
// }





package com.sentry;

import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientResponseException;

@RestController
@RequestMapping("/api")
public class CheckController {
    private final JdbcTemplate db;
    private final RestClient python;

    public CheckController(JdbcTemplate db, @Value("${ml.url}") String url) {
        this.db = db;
        this.python = RestClient.builder()
                .requestFactory(new SimpleClientHttpRequestFactory())
                .baseUrl(url).build();
    }

    @GetMapping("/models")
    public List<?> models() {
        return python.get().uri("/models").retrieve().body(List.class);
    }

    @PostMapping("/train")
    public ResponseEntity<String> train(@RequestParam String target,
            @RequestParam String name, @RequestBody String csv) {
        try {
            return ResponseEntity.ok(python.post()
                    .uri("/train?target={t}&name={n}", target, name)
                    .header("Content-Type", "text/plain;charset=UTF-8")
                    .body(csv).retrieve().body(String.class));
        } catch (RestClientResponseException e) {
            return ResponseEntity.status(e.getStatusCode()).body(e.getResponseBodyAsString());
        }
    }

    @PostMapping("/check/{scenario}")
    public Map<?, ?> check(@PathVariable String scenario, @RequestParam String dataset) {
        return save(python.get().uri("/check/{s}?dataset={d}", scenario, dataset)
                .retrieve().body(Map.class));
    }

    @PostMapping("/upload")
    public ResponseEntity<?> upload(@RequestBody String csv) {
        try {
            return ResponseEntity.ok(save(python.post().uri("/check-csv")
                    .header("Content-Type", "text/plain;charset=UTF-8")
                    .body(csv).retrieve().body(Map.class)));
        } catch (RestClientResponseException e) {
            return ResponseEntity.status(e.getStatusCode())
                    .header("Content-Type", "application/json")
                    .body(e.getResponseBodyAsString());
        }
    }

    @GetMapping("/history")
    public List<Map<String, Object>> history() {
        return db.queryForList("SELECT * FROM results ORDER BY id DESC LIMIT 10");
    }

    @GetMapping("/history/all")
    public List<Map<String, Object>> allHistory() {
        return db.queryForList("SELECT * FROM results ORDER BY id DESC");
    }

    private Map<?, ?> save(Map<?, ?> r) {
        db.update("INSERT INTO results (dataset, summary, scenario, status, broken_rules, "
                + "drifted_columns, outlier_percent, confidence) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                r.get("dataset"), r.get("summary"), r.get("scenario"), r.get("status"),
                r.get("brokenRules"), r.get("driftedColumns"), r.get("outlierPercent"),
                r.get("confidence"));
        return r;
    }
}