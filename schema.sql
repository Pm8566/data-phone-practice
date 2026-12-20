CREATE TABLE assets (
asset_id	INTEGER PRIMARY KEY,
serial 		TEXT NOT NULL,
asset_type	TEXT,
brand		TEXT,
received_date	TEXT,
status		TEXT,
value_gbp	REAL
);

INSERT INTO assets VALUES
(1,'SN1001','Laptop','Dell','2026-09-01','Erased',120),
(2,'SN1002','Laptop','HP','2026-09-01','Awaiting erasure',95),
(3,'SN1003','Desktop','Lenovo','2026-09-03','Recycled',0),
(4,'SN1004','Phone','Apple','2026-09-05','Erased',180),
(5,'SN1005','Server','Dell','2026-09-08','Awaiting erasure',300),
(6,'SN1006','Laptop','Lenovo','2026-09-10','Resold',150),
(7,'SN1007','Phone','Samsung','2026-09-10','Erased',70),
(8,'SN1008','Desktop','HP','2026-09-12','Resold',60);

-- Added Dec 2026: customers, jobs and the link between jobs and assets (for JOIN questions).
CREATE TABLE customers (
customer_id	INTEGER PRIMARY KEY,
name		TEXT NOT NULL,
sector		TEXT,
city		TEXT
);

INSERT INTO customers VALUES
(1,'Northgate Bank','Finance','London'),
(2,'Riverside NHS Trust','Health','Leeds'),
(3,'Kolner Logistik','Logistics','Cologne'),
(4,'Brightwave Schools','Education','Milton Keynes'),
(5,'Apex Insurance','Finance','Manchester');

CREATE TABLE jobs (
job_id		INTEGER PRIMARY KEY,
customer_id	INTEGER,
job_type	TEXT,
start_date	TEXT,
end_date	TEXT,
devices		INTEGER
);

INSERT INTO jobs VALUES
(101,1,'Onsite erasure','2026-09-01','2026-09-02',40),
(102,2,'Collection','2026-09-03','2026-09-03',25),
(103,3,'Onsite erasure','2026-09-07','2026-09-11',1500),
(104,1,'Collection','2026-09-10','2026-09-10',12),
(105,4,'Collection','2026-09-12',NULL,30),
(106,2,'Onsite erasure','2026-09-15',NULL,60);

CREATE TABLE job_assets (
asset_id	INTEGER,
job_id		INTEGER
);

INSERT INTO job_assets VALUES
(1,101),(2,102),(3,102),(4,101),(5,103),(6,104),(7,104),(8,105);
