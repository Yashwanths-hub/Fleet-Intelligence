"# CATERPILLAR_HACKS" 
Fleet Intelligence SystemWinner — Caterpillar HackathonA real-time equipment monitoring and fleet operations platform built to replace manual, spreadsheet-based machine tracking with live telemetry streaming, sub-second state visibility, and persistent operational analytics.Problem StatementIndustrial and construction fleet teams often rely on fragmented spreadsheets and delayed manual logs to track equipment status, utilization, and maintenance flags across job sites. This creates blind spots in live machine health, slow incident response, and heavy manual reconciliation overhead.Solution OverviewThe Fleet Intelligence System ingests continuous equipment telemetry updates, processes status events asynchronously, serves real-time machine state for instant dashboard visibility, and stores historical records for operational reporting and trend analysis.Key CapabilitiesReal-Time Telemetry Streaming: Ingests high-frequency equipment status updates (operating state, engine metrics, location, fault alerts) via Apache Kafka without blocking upstream data producers.Low-Latency Live State Layer: Maintains current per-equipment state in Redis for sub-millisecond read queries across fleet dashboards.Durable Historical Persistence: Stores structured time-series telemetry and equipment metadata in PostgreSQL for auditability and utilization analytics.RESTful Fleet APIs: Exposes clean Spring Boot REST endpoints for querying live fleet status, filtering active alerts, and inspecting historical machine performance.System Architecture+-----------------------+       +---------------------+       +--------------------------+
|  Equipment Telemetry  | ----> |    Apache Kafka     | ----> |  Spring Boot Consumers   |
|  (Status & Alerts)    |       |  (Event Streaming)  |       |  (Validation & Routing)  |
+-----------------------+       +---------------------+       +------------+-------------+
                                                                           |
                                                   +-----------------------+-----------------------+
                                                   |                                               |
                                                   v                                               v
                                      +-------------------------+                     +-------------------------+
                                      |          Redis          |                     |       PostgreSQL        |
                                      | (Hot Live Fleet State)  |                     |  (Historical Telemetry) |
                                      +------------+------------+                     +------------+------------+
                                                   |                                               |
                                                   +-----------------------+-----------------------+
                                                                           |
                                                                           v
                                                              +-------------------------+
                                                              |  Spring Boot REST API   |
                                                              |   & Operator Dashboard  |
                                                              +-------------------------+
Architectural HighlightsDecoupled Read/Write Paths: Separating live state reads (Redis) from durable historical writes (PostgreSQL) prevents database read/write contention during bursty telemetry ingestion.Event-Driven Scalability: Using Apache Kafka buffers incoming equipment events and allows consumer services to scale independently under load.Tech StackBackend Framework: Java, Spring Boot, RESTful APIsEvent Streaming: Apache KafkaIn-Memory State Cache: RedisRelational Database: PostgreSQLBuild & Tooling: Maven, GitGetting StartedPrerequisitesJava 17+Maven 3.8+Apache Kafka (running locally or via Docker)Redis (running on port 6379)PostgreSQL (running on port 5432)Local SetupClone the repositorygit clone https://github.com/Yashwanths-hub/<your-repo-name>.git
cd <your-repo-name>
Configure environment / application properties
Update src/main/resources/application.properties (or environment variables) with your local service credentials:spring.datasource.url=jdbc:postgresql://localhost:5432/fleet_db
spring.datasource.username=postgres
spring.datasource.password=your_password

spring.data.redis.host=localhost
spring.data.redis.port=6379

spring.kafka.bootstrap-servers=localhost:9092
Build and run the applicationmvn clean install
mvn spring-boot:run
Core API Endpoints (Example / Adjust to Match Your Controllers)MethodEndpointDescriptionPOST/api/telemetryPublish an incoming equipment telemetry event to KafkaGET/api/fleet/statusFetch live status of all active equipment from RedisGET/api/fleet/{equipmentId}Retrieve current state and recent history for a single machineGET/api/fleet/alertsList active fault and maintenance alerts across sitesMy ContributionsDesigned and implemented the Apache Kafka producer/consumer pipeline for asynchronous equipment telemetry processing.Built the Redis real-time state management layer to serve fast live equipment status lookups.Developed Spring Boot REST APIs and PostgreSQL persistence models to support real-time dashboards and historical reporting.Delivered the live end-to-end technical demo to Caterpillar engineering and business stakeholders, winning the Caterpillar Hackathon.
