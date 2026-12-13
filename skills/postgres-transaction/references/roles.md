# Who runs the second statement?

Inspect grants including inheritance, ownership, BYPASSRLS, FORCE ROW LEVEL SECURITY, effective role and any view or privileged function changing execution identity. Superusers and BYPASSRLS roles bypass policies. Owners generally do too unless forced. Review USING for visible existing rows, WITH CHECK for proposed rows and how policies combine. RLS does not govern TRUNCATE. Check the rights separately.

The [fixture](tenant.sql) trusts one application to bind a verified tenant. A client-settable setting cannot authenticate a tenant. A shared role with unconstrained SQL needs a different trust boundary. Bind scope locally inside a transaction, keep every statement on that transaction and start with a clean session. A local setting can revert to an older session value. Clear inherited session scope at the connection owner. Handle absent and reset values deliberately.

As the real non-owner application role on a reused backend, verify an allowed read and write, invisible peer rows, rejected foreign writes and a subsequent trusted read of final state. Exercise both rollback and commit followed by missing scope and a different tenant. Distinguish zero rows from a permission error. Repeat through deployed views, driver and pooler before claiming end-to-end isolation.
