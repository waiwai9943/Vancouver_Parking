import { Pool } from 'pg';

const globalForPg = global as unknown as {
  pgPool: Pool | undefined;
};

// PostgreSQL connection using the connection string from environment variables.
// In development, we attach the pool to the global object to prevent 
// exhausting the connection limit due to hot reloading.
export const pool =
  globalForPg.pgPool ??
  new Pool({
    connectionString: process.env.DATABASE_URL,
    // Add additional sizing/SSL config if necessary for your hosting provider
  });

if (process.env.NODE_ENV !== 'production') globalForPg.pgPool = pool;

export default pool;
