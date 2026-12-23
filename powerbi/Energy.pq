let
    Source = PostgreSQL.Database("localhost:55433", "voltgo"),
    Energy = Source{[Schema="mart",Item="stg_energy"]}[Data]
in
    Energy
