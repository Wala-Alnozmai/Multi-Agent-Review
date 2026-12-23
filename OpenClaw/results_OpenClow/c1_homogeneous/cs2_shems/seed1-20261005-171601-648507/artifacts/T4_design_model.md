@startuml

## Sequence Diagrams

### Register for Course

```plantuml
@startuml
sequenceDiagram
participant Resident as r
participant Course as c
participant Utility as u
participant WeatherForecastAPI as wf
participant UtilityTariffAPI as ut

r->>c: registerForCourse(courseID: String)
alt isCourseAvailable
    c->>r: courseAvailable
    r->>c: confirmRegistration
else courseNotAvailable
    c->>r: courseNotAvailable
end

r->>u: receiveTariffSignals
u->>r: tariffSignals

r->>wf: receiveForecast
wf->>r: forecast

r->>ut: receiveTariff
ut->>r: tariff

@enduml
```

### Get Forecast

```plantuml
@startuml
sequenceDiagram
participant Resident as r
participant WeatherForecastAPI as wf

r->>wf: getForecast
wf->>r: forecast

@enduml
```

### Get Tariff

```plantuml
@startuml
sequenceDiagram
participant Resident as r
participant UtilityTariffAPI as ut

r->>ut: getTariff
ut->>r: tariff

@enduml
```

### Get Tariff Signals

```plantuml
@startuml
sequenceDiagram
participant Resident as r
participant Utility as u

r->>u: getTariffSignals
u->>r: tariffSignals

@enduml
```

## Design Class Diagram

```plantuml
@startuml
class Resident {
  +studentID: String
  +preferences: Preferences
  +overrides: Overrides
  +Utility: Utility
  +WeatherForecastAPI: WeatherForecastAPI
  +UtilityTariffAPI: UtilityTariffAPI

  +registerForCourse(courseID: String): boolean
  +getForecast(): WeatherForecast
  +getTariff(): UtilityTariff
  +getTariffSignals(): UtilityTariffSignals

  -constructor(studentID: String, preferences: Preferences, overrides: Overrides)
}

class Preferences {
  +getPreference(): String
  -constructor()
}

class Overrides {
  +getOverride(): String
  -constructor()
}

class Utility {
  +getTariffSignals(): UtilityTariffSignals
  -constructor()
}

class WeatherForecastAPI {
  +getForecast(): WeatherForecast
  -constructor()
}

class UtilityTariffAPI {
  +getTariff(): UtilityTariff
  -constructor()
}

class WeatherForecast {
  +getWeatherData(): String
  -constructor()
}

class UtilityTariff {
  +getTariffData(): String
  -constructor()
}

class UtilityTariffSignals {
  +getSignals(): String
  -constructor()
}

Resident -- "has" preferences
Resident -- "has" overrides
Resident --> Utility : receives tariff signals from
Resident --> WeatherForecastAPI : receives forecast from
Resident --> UtilityTariffAPI : receives tariff from

@enduml
```