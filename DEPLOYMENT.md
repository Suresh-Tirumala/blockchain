# Vercel Deployment Checklist

This project needs both a SQL database and optional blockchain RPC settings in production.

## Required for login and registration

Set this in Vercel project environment variables:

- `DATABASE_URL`

Example:

```text
postgresql://USER:PASSWORD@HOST:PORT/DBNAME
```

After adding it, redeploy and run migrations:

```powershell
$env:DATABASE_URL="your-postgres-url"
python block_hunter\manage.py migrate
```

## Optional blockchain support

Set these only if you want on-chain logging enabled:

- `ENABLE_BLOCKCHAIN=true`
- `BLOCKCHAIN_RPC_URL=https://your-rpc-endpoint`
- `BLOCKCHAIN_CONTRACT_ADDRESS=0xYourContractAddress`

If these are missing, the app still runs, but blockchain writes are skipped.

## Why SQLite is not enough on Vercel

`sqlite3` works locally, but Vercel functions cannot use the bundled database file for production writes. Registration, login-backed data, and prediction history need PostgreSQL or another external writable database.
