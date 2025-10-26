docker run --name flow_engine_db \
	-e POSTGRES_USER=postgres \
	-e POSTGRES_PASSWORD=password \
	-e POSTGRES_DB=mydb\
	-p 5432:5432\
	-d postgres
