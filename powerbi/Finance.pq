let
    Source = PostgreSQL.Database("localhost:55433", "voltgo"),
    Finance = Source{[Schema="mart",Item="payment_reconciliation"]}[Data]
in
    Finance
