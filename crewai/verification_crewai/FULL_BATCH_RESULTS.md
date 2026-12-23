# CrewAI full batch results (seed 1)

| Config | Case | Completeness | Consistency | Java compiled | Generated JUnit tests | Acceptance checks | Same as Hermes? |
|---|---|---:|---:|---|---|---|---|
| C1 | CS1 | 0.3529 | 0.5741 | Passed | 17/17 passed | 2/7 passed | Yes |
| C1 | CS2 | 0.4375 | 0.5741 | Passed | 19/19 passed | 2/8 passed | No (0/6 artifacts) |
| C1 | CS4 | 0.1176 | 0.5787 | Passed | 23/24 passed | 5/7 passed | No (0/6 artifacts) |
| C2 | CS1 | 0.5294 | 0.6944 | Failed | Not executed | Not executed | Yes |
| C2 | CS2 | 0.4375 | 0.4995 | Passed | Not executed | 0/8 passed | Yes |
| C2 | CS4 | 0.2941 | 0.7315 | Failed | Not executed | Not executed | Yes |
| C3 | CS1 | 0.4118 | 0.6398 | Failed | Not executed | Not executed | No (5/6 artifacts) |
| C3 | CS2 | 0.1875 | 0.1444 | Failed | Not executed | Not executed | Yes |
| C3 | CS4 | 0.4118 | 0.5579 | Passed | Not executed | 4/7 passed | Yes |
| C4 | CS1 | 0.2941 | 0.5370 | Failed | Not executed | Not executed | Yes |
| C4 | CS2 | 0.5000 | 0.7185 | Failed | Not executed | Not executed | Yes |
| C4 | CS4 | 0.2941 | 0.6898 | Passed | Test compilation failed | 5/7 passed | Yes |

## Configuration means

| Config | Mean completeness | Mean consistency | Java compiled | Hermes completeness | Hermes consistency |
|---|---:|---:|---:|---:|---:|
| C1 | 0.3027 | 0.5756 | 3/3 | 0.3002 | 0.5299 |
| C2 | 0.4203 | 0.6418 | 1/3 | 0.4203 | 0.6418 |
| C3 | 0.3370 | 0.4474 | 1/3 | 0.3370 | 0.4474 |
| C4 | 0.3627 | 0.6484 | 1/3 | 0.3627 | 0.6484 |
