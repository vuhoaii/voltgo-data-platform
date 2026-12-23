select * from {{ ref('network_daily') }} where valid_stations + incomplete <> stations or alerts > valid_stations
