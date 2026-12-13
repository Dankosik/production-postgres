CREATE ROLE reader_app LOGIN NOSUPERUSER NOBYPASSRLS;
CREATE TABLE tenant_note(tenant int NOT NULL, note text NOT NULL);
INSERT INTO tenant_note VALUES (1,'one'), (2,'two');
ALTER TABLE tenant_note ENABLE ROW LEVEL SECURITY;
GRANT SELECT, INSERT ON tenant_note TO reader_app;
CREATE POLICY own_note ON tenant_note TO reader_app
    USING (tenant = nullif(current_setting('app.tenant', true),'')::int)
    WITH CHECK (tenant = nullif(current_setting('app.tenant', true),'')::int);
