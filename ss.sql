CREATE TABLE IF NOT EXISTS "Apartments" (
	"apartment_number" INTEGER NOT NULL UNIQUE,
	"street" VARCHAR NOT NULL,
	"house" VARCHAR NOT NULL,
	"flat" INTEGER NOT NULL,
	"residents_count" INTEGER NOT NULL,
	"area" REAL NOT NULL,
	PRIMARY KEY("apartment_number")
);

CREATE TABLE IF NOT EXISTS "Tenants" (
	"account_number" INTEGER NOT NULL UNIQUE,
	"full_name" VARCHAR NOT NULL,
	"phone" VARCHAR,
	"apartment_number" INTEGER NOT NULL UNIQUE,
	PRIMARY KEY("account_number"),
	FOREIGN KEY ("apartment_number") REFERENCES "Apartments"("apartment_number")
	ON UPDATE NO ACTION ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS "Services" (
	"service_code" INTEGER NOT NULL UNIQUE,
	"service_type" VARCHAR NOT NULL,
	"unit" VARCHAR NOT NULL,
	"tariff" REAL NOT NULL,
	PRIMARY KEY("service_code")
);

CREATE TABLE IF NOT EXISTS "Payments" (
	"payment_number" INTEGER NOT NULL UNIQUE,
	"service_code" INTEGER NOT NULL,
	"account_number" INTEGER NOT NULL,
	"consumed_units" REAL NOT NULL,
	"due_date" DATE NOT NULL,
	"paid_timely" INTEGER NOT NULL,
	"payment_date" DATE,
	PRIMARY KEY("payment_number"),
	FOREIGN KEY ("service_code") REFERENCES "Services"("service_code")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("account_number") REFERENCES "Tenants"("account_number")
	ON UPDATE NO ACTION ON DELETE CASCADE
);
