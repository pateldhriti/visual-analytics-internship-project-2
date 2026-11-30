```mermaid
%%{init: {"flowchart": {"rankSpacing": 26, "nodeSpacing": 28}}}%%
flowchart TB
    A["Statistics Canada + CMHC<br/>27 official files"] --> B["Python ETL<br/>check, extract, reshape, load"]
    B --> C[("PostgreSQL warehouse<br/>8 dimensions, 9 facts, 59 views")]
    C --> D["Apache Superset<br/>6 dashboards, 38 tabs"]
    C --> E["Figure export<br/>export_site_highlights.py"]
    E --> F["React website<br/>story pages"]
    F -. "Open the dashboard" .-> D
    U(["Visitor"]) --> F
    U --> D
```

```mermaid
%%{init: {"flowchart": {"rankSpacing": 26, "nodeSpacing": 28}}}%%
flowchart TB
    S([Start: scheduled_refresh.py]) --> A["Download changed tables<br/>fetch_raw_data.py"]
    A --> G{"Schema guard:<br/>27 files unchanged?"}
    G -- No --> X["Stop and write an alert<br/>dashboards keep the last good data"]
    X --> E1([End: fix the extract or update the snapshot])
    G -- Yes --> C["Extract and reshape each file<br/>extract_*.py → long-format CSV"]
    C --> K{"Extract checks<br/>pass?"}
    K -- No --> X
    K -- Yes --> D["Load the warehouse<br/>dimensions and fact tables"]
    D --> V["Validate the load<br/>row counts, ranges, duplicates"]
    V --> W["Rebuild the 59 SQL views"]
    W --> P["Build dashboards (Superset API)<br/>and export website figures"]
    P --> E2([End: dashboards and website updated])
```

```mermaid
%%{init: {"flowchart": {"rankSpacing": 26, "nodeSpacing": 28}}}%%
flowchart TB
    A([Task from the sprint board]) --> B["New branch<br/>one body of work"]
    B --> C["Change code, SQL or docs<br/>run tests and builders locally"]
    C --> D["Pull request"]
    D --> E{"CI checks<br/>pass?"}
    E -- No --> C
    E -- Yes --> F["Review, then merge to main<br/>(merge commit)"]
    F --> G["Export data package<br/>load into whva on psql.cs.uwindsor.ca"]
    G --> H["Build dashboards on apss<br/>build_all_dashboards.py --env .env.apss"]
    H --> I["Build website (link mode)<br/>copy to /var/www/whva"]
    I --> J{"Health checks<br/>pass?"}
    J -- No --> R["Roll back: previous build<br/>or last night's backup"]
    R --> C
    J -- Yes --> K([Released])
```
