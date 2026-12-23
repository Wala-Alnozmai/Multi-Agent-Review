Domain Classes:
  - Resident: account, preferences, overrides
  - Utility: tariffSignals
  - WeatherForecastAPI: forecast
  - UtilityTariffAPI: tariff

Associations:
  - Resident -- preferences : has
  - Resident -- overrides : has
  - Resident -- Utility : receives tariff signals from
  - Resident -- WeatherForecastAPI : receives forecast from
  - Resident -- UtilityTariffAPI : receives tariff from

UML Domain Model (PlantUML):
@startuml
class Resident
class Utility
class WeatherForecastAPI
class UtilityTariffAPI

Resident -- "has" preferences : 1
Resident -- "has" overrides : 1
Resident --> Utility : receives tariff signals from 1
Resident --> WeatherForecastAPI : receives forecast from 1
Resident --> UtilityTariffAPI : receives tariff from 1

@enduml