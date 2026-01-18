# Air-Gapped Deployment Guide for Langfuse

This guide provides step-by-step instructions for deploying Langfuse in an air-gapped environment (no internet connectivity).

## Prerequisites

- Docker and Docker Compose installed on the target system
- All required Docker images transferred to the target system (see below)
- Ability to generate secure random values for secrets

## Required Docker Images

The following Docker images must be pre-pulled and transferred to your air-gapped environment:

```bash
# Core Langfuse services
docker.io/langfuse/langfuse:3
docker.io/langfuse/langfuse-worker:3

# Database services
docker.io/postgres:17
docker.io/clickhouse/clickhouse-server:25.8
docker.io/redis:7

# Object storage
cgr.dev/chainguard/minio:latest
```

### Image Transfer Procedure

#### On a System with Internet Access:

1. **Pull all required images**:
   ```bash
   docker pull docker.io/langfuse/langfuse:3
   docker pull docker.io/langfuse/langfuse-worker:3
   docker pull docker.io/postgres:17
   docker pull docker.io/clickhouse/clickhouse-server:25.8
   docker pull docker.io/redis:7
   docker pull cgr.dev/chainguard/minio:latest
   ```

2. **Save images to tar files**:
   ```bash
   docker save -o langfuse-web-3.tar docker.io/langfuse/langfuse:3
   docker save -o langfuse-worker-3.tar docker.io/langfuse/langfuse-worker:3
   docker save -o postgres-17.tar docker.io/postgres:17
   docker save -o clickhouse-25.8.tar docker.io/clickhouse/clickhouse-server:25.8
   docker save -o redis-7.tar docker.io/redis:7
   docker save -o minio-latest.tar cgr.dev/chainguard/minio:latest
   ```

3. **Transfer tar files** to your air-gapped system using approved methods (USB drive, secure file transfer, etc.)

#### On the Air-Gapped System:

4. **Load images from tar files**:
   ```bash
   docker load -i langfuse-web-3.tar
   docker load -i langfuse-worker-3.tar
   docker load -i postgres-17.tar
   docker load -i clickhouse-25.8.tar
   docker load -i redis-7.tar
   docker load -i minio-latest.tar
   ```

5. **Verify all images are available**:
   ```bash
   docker images | grep -E "langfuse|postgres|clickhouse|redis|chainguard/minio"
   ```

## Pre-Deployment Security Checklist

> **⚠️ CRITICAL**: Update all default credentials before deployment!

### Generate Secure Secrets

Run these commands to generate secure random values:

```bash
# Generate NEXTAUTH_SECRET
openssl rand -base64 32

# Generate SALT
openssl rand -base64 16

# Generate ENCRYPTION_KEY
openssl rand -hex 32
```

### Configuration Steps

1. **Copy environment template**:
   ```bash
   cp .env.example .env
   ```

2. **Edit `.env` file** and update ALL values marked with `# CHANGEME`:

   **Must Change**:
   - `NEXTAUTH_SECRET` - Use output from `openssl rand -base64 32`
   - `SALT` - Use output from `openssl rand -base64 16`
   - `ENCRYPTION_KEY` - Use output from `openssl rand -hex 32`
   - `POSTGRES_PASSWORD` - Choose a strong password
   - `DATABASE_URL` - Update with your Postgres password
   - `CLICKHOUSE_PASSWORD` - Choose a strong password
   - `REDIS_AUTH` - Choose a strong password
   - `MINIO_ROOT_PASSWORD` - Choose a strong password
   - All `*_SECRET_ACCESS_KEY` values - Set to match MINIO_ROOT_PASSWORD

   **Optional**:
   - Headless initialization settings (recommended for automated setup)
   - Email/SMTP configuration (if needed)

3. **Set proper file permissions**:
   ```bash
   chmod 600 .env
   ```

## Deployment Steps

### 1. Validate Configuration

```bash
# Validate docker-compose.yml syntax and view resolved configuration
docker compose config
```

### 2. Start Services

```bash
# Start all services in detached mode
docker compose up -d
```

### 3. Monitor Startup

```bash
# Watch logs for all services
docker compose logs -f

# Or watch specific service
docker compose logs -f langfuse-web
```

**Expected startup sequence**:
1. Postgres, Redis, ClickHouse, MinIO start and become healthy (30-60 seconds)
2. Database migrations run automatically
3. langfuse-worker starts
4. langfuse-web starts and becomes ready (~2-3 minutes total)

### 4. Verify Service Health

```bash
# Check all containers are running and healthy
docker compose ps

# Expected output: All services show "Up" and "healthy" status
```

### 5. Access Langfuse

Open your browser and navigate to:
- **Langfuse Web UI**: http://localhost:3000
- **MinIO Console** (optional): http://localhost:9091

## Post-Deployment Verification

### Test Application Functionality

1. **Access the web interface** at http://localhost:3000
2. **Create an account** (or login with headless init credentials)
3. **Create a project** or verify auto-created project
4. **Test trace ingestion** using the Langfuse SDK
5. **Verify data persistence**:
   ```bash
   # Restart services
   docker compose restart
   
   # Verify data is still present after restart
   ```

### Verify Network Isolation

To ensure no outbound connections are attempted:

```bash
# Monitor network connections (optional)
docker compose exec langfuse-web sh
# Inside container: netstat -an | grep ESTABLISHED
```

All connections should be internal to the Docker network.

## Maintenance

### View Logs

```bash
# All services
docker compose logs

# Specific service
docker compose logs langfuse-web

# Follow logs in real-time
docker compose logs -f
```

### Restart Services

```bash
# Restart all services
docker compose restart

# Restart specific service
docker compose restart langfuse-web
```

### Stop Services

```bash
# Stop all services (data is preserved)
docker compose down

# Stop and remove volumes (⚠️ deletes all data)
docker compose down -v
```

### Backup Data

```bash
# Backup all volumes
docker run --rm -v langfuse_postgres_data:/data -v $(pwd):/backup ubuntu tar czf /backup/postgres-backup.tar.gz /data
docker run --rm -v langfuse_clickhouse_data:/data -v $(pwd):/backup ubuntu tar czf /backup/clickhouse-backup.tar.gz /data
docker run --rm -v langfuse_minio_data:/data -v $(pwd):/backup ubuntu tar czf /backup/minio-backup.tar.gz /data
```

## Troubleshooting

### Services Won't Start

**Check logs**:
```bash
docker compose logs
```

**Common issues**:
- Port conflicts: Check if ports 3000, 3030, 5432, 6379, 8123, 9000, 9090, 9091 are available
- Insufficient disk space: Check `df -h`
- Memory constraints: Ensure at least 4GB RAM available

### Database Connection Errors

**Verify database is ready**:
```bash
docker compose exec postgres pg_isready -U postgres
```

**Check DATABASE_URL format**:
```
postgresql://[user]:[password]@postgres:5432/[database]
```

### MinIO/S3 Upload Failures

**Check MinIO is running**:
```bash
docker compose exec minio mc ready local
```

**Verify bucket was created**:
```bash
docker compose exec minio ls /data/
# Should see 'langfuse' directory
```

### Cannot Access UI at localhost:3000

**Check if langfuse-web is ready**:
```bash
docker compose logs langfuse-web | grep "Ready"
```

**Verify port binding**:
```bash
docker compose ps | grep langfuse-web
# Should show 0.0.0.0:3000->3000/tcp
```

### Health Check Failures

**View health status**:
```bash
docker compose ps
```

**If service is unhealthy, check specific logs**:
```bash
docker compose logs [service-name]
```

## Security Recommendations

1. **Firewall Configuration**: Only expose port 3000 (Langfuse UI) externally if needed
2. **Regular Updates**: Periodically update Docker images following the same transfer procedure
3. **Backup Strategy**: Implement regular backups of all data volumes
4. **Access Control**: Use strong passwords for all services
5. **Network Segmentation**: Keep Langfuse in isolated network segment if possible

## Additional Resources

- [Langfuse Self-Hosting Documentation](https://langfuse.com/self-hosting)
- [Langfuse Configuration Guide](https://langfuse.com/self-hosting/configuration)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
