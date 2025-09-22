# 🏗️ News Automation Architecture

## Tổng quan hệ thống

News Automation là một hệ thống microservices được thiết kế để tự động hóa quy trình thu thập, xử lý và tạo nội dung tin tức. Hệ thống sử dụng kiến trúc event-driven với các service riêng biệt cho từng chức năng.

## 🎯 Mục tiêu thiết kế

- **Scalability**: Có thể mở rộng theo chiều ngang
- **Reliability**: Xử lý lỗi và retry mechanism
- **Maintainability**: Code dễ bảo trì và mở rộng
- **Performance**: Xử lý async và caching
- **Security**: Authentication và authorization

## 🏛️ Kiến trúc tổng thể

```
┌─────────────────────────────────────────────────────────────────┐
│                        Client Layer                            │
├─────────────────────────────────────────────────────────────────┤
│  Web UI  │  Mobile App  │  API Client  │  External Services   │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      API Gateway Layer                         │
├─────────────────────────────────────────────────────────────────┤
│  Nginx  │  Load Balancer  │  Rate Limiting  │  Authentication  │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Application Layer                         │
├─────────────────────────────────────────────────────────────────┤
│  FastAPI  │  REST API  │  WebSocket  │  GraphQL (Future)      │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Service Layer                             │
├─────────────────────────────────────────────────────────────────┤
│ RSS Service │ AI Service │ Image Service │ Article Service     │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Data Layer                                │
├─────────────────────────────────────────────────────────────────┤
│ PostgreSQL │ Redis │ File Storage │ External APIs              │
└─────────────────────────────────────────────────────────────────┘
```

## 🔧 Component Details

### 1. API Gateway (Nginx)
- **Chức năng**: Reverse proxy, load balancing, SSL termination
- **Cấu hình**: Rate limiting, CORS, static file serving
- **Monitoring**: Access logs, error logs

### 2. FastAPI Application
- **Framework**: FastAPI với async/await
- **Features**: 
  - Auto-generated OpenAPI documentation
  - Request/Response validation với Pydantic
  - Dependency injection
  - Background tasks
- **Security**: JWT authentication, CORS middleware

### 3. Service Layer

#### RSS Service
```python
class RSSService:
    - fetch_articles_from_source()
    - process_entry()
    - update_source_status()
    - fetch_all_sources()
```

**Responsibilities:**
- Thu thập tin tức từ RSS feeds
- Filter theo keywords
- Parse và clean data
- Update source status

#### AI Service
```python
class AIService:
    - summarize_text()
    - translate_text()
    - process_article()
    - extract_country()
```

**Responsibilities:**
- Tóm tắt bài viết với BART model
- Dịch thuật EN → VI với mBART
- Extract country từ title
- Manage AI model lifecycle

#### Image Service
```python
class ImageService:
    - download_image()
    - process_article_images()
    - create_tiktok_image()
    - create_summary_image()
```

**Responsibilities:**
- Download và cache images
- Process images cho TikTok format
- Tạo text overlay
- Optimize image quality

#### Article Service
```python
class ArticleService:
    - create_article()
    - get_articles()
    - update_article()
    - fetch_and_process_articles()
```

**Responsibilities:**
- CRUD operations cho articles
- Orchestrate processing pipeline
- Business logic validation
- Statistics và reporting

### 4. Data Layer

#### PostgreSQL Database
```sql
-- Tables
articles (id, title, summary, link, source, published_at, ...)
rss_sources (id, name, url, keywords, enabled, ...)
processing_jobs (id, job_type, status, progress, ...)
```

**Features:**
- ACID compliance
- JSON columns cho flexible data
- Full-text search
- Connection pooling

#### Redis Cache
- Session storage
- API response caching
- Rate limiting counters
- Background job queues

#### File Storage
```
uploads/          # User uploaded files
outputs/          # Generated content
temp/            # Temporary processing files
```

## 🔄 Data Flow

### 1. RSS Fetching Flow
```
RSS Sources → RSS Service → Database → Background Worker → AI Processing
```

1. **Scheduled Trigger**: Cron job hoặc background worker
2. **RSS Fetching**: Lấy data từ multiple sources
3. **Filtering**: Apply keywords và exclude rules
4. **Storage**: Save articles to database
5. **Processing**: Trigger AI processing pipeline

### 2. Article Processing Flow
```
Article → AI Service → Image Service → Database → API Response
```

1. **Text Processing**: Summarization + Translation
2. **Image Processing**: Download + TikTok format
3. **Metadata Extraction**: Authors, keywords, country
4. **Storage**: Update article với processed data
5. **Response**: Return processed article

### 3. API Request Flow
```
Client → Nginx → FastAPI → Service Layer → Database → Response
```

1. **Authentication**: JWT token validation
2. **Rate Limiting**: Check request limits
3. **Validation**: Pydantic schema validation
4. **Business Logic**: Service layer processing
5. **Database**: Query/update operations
6. **Response**: JSON response với proper headers

## 🚀 Performance Optimizations

### 1. Database Optimizations
- **Indexing**: Strategic indexes cho frequent queries
- **Connection Pooling**: Async connection pool
- **Query Optimization**: N+1 query prevention
- **Partitioning**: Table partitioning cho large datasets

### 2. Caching Strategy
- **API Response Caching**: Redis cho frequent requests
- **Model Caching**: AI models in memory
- **Image Caching**: CDN cho static images
- **Database Query Caching**: Query result caching

### 3. Async Processing
- **Background Tasks**: Celery hoặc FastAPI background tasks
- **Async I/O**: All database và external API calls
- **Concurrent Processing**: Parallel article processing
- **Queue Management**: Priority queues cho different job types

## 🔒 Security Architecture

### 1. Authentication & Authorization
- **JWT Tokens**: Stateless authentication
- **Role-based Access**: Admin, User, API roles
- **API Keys**: For external integrations
- **Rate Limiting**: Per-user và per-IP limits

### 2. Data Security
- **Encryption**: Sensitive data encryption
- **Input Validation**: Comprehensive input sanitization
- **SQL Injection Prevention**: Parameterized queries
- **XSS Protection**: Output encoding

### 3. Infrastructure Security
- **HTTPS**: SSL/TLS encryption
- **Network Security**: VPC, security groups
- **Secrets Management**: Environment variables
- **Audit Logging**: Comprehensive audit trail

## 📊 Monitoring & Observability

### 1. Logging
- **Structured Logging**: JSON format với correlation IDs
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Centralized Logging**: ELK stack hoặc similar
- **Request Tracing**: End-to-end request tracking

### 2. Metrics
- **Application Metrics**: Response times, error rates
- **Business Metrics**: Articles processed, success rates
- **Infrastructure Metrics**: CPU, memory, disk usage
- **Custom Metrics**: AI model performance, cache hit rates

### 3. Alerting
- **Health Checks**: Automated health monitoring
- **Error Alerts**: Real-time error notifications
- **Performance Alerts**: SLA breach notifications
- **Capacity Alerts**: Resource usage warnings

## 🔄 Deployment Architecture

### 1. Containerization
```dockerfile
# Multi-stage build
FROM python:3.11-slim as builder
# Install dependencies
FROM python:3.11-slim as runtime
# Copy application
```

### 2. Orchestration
```yaml
# docker-compose.yml
services:
  api:        # FastAPI application
  worker:     # Background worker
  db:         # PostgreSQL database
  redis:      # Cache và queue
  nginx:      # Reverse proxy
```

### 3. CI/CD Pipeline
```
Code Push → GitHub Actions → Build → Test → Deploy → Monitor
```

1. **Build**: Docker image creation
2. **Test**: Unit tests, integration tests
3. **Deploy**: Rolling deployment
4. **Monitor**: Health checks và rollback

## 🔮 Future Enhancements

### 1. Microservices Migration
- **Service Decomposition**: Split into smaller services
- **API Gateway**: Kong hoặc similar
- **Service Mesh**: Istio cho service communication
- **Event Streaming**: Apache Kafka cho async communication

### 2. Advanced AI Features
- **Sentiment Analysis**: Article sentiment detection
- **Topic Modeling**: Automatic topic classification
- **Content Recommendation**: ML-based recommendations
- **Real-time Translation**: Streaming translation

### 3. Scalability Improvements
- **Horizontal Scaling**: Auto-scaling based on load
- **CDN Integration**: Global content delivery
- **Database Sharding**: Horizontal database scaling
- **Caching Layers**: Multi-level caching strategy

## 📈 Performance Benchmarks

### Target Metrics
- **API Response Time**: < 200ms (95th percentile)
- **Throughput**: 1000+ requests/second
- **Availability**: 99.9% uptime
- **Processing Time**: < 30 seconds per article
- **Memory Usage**: < 512MB per container
- **Database Queries**: < 100ms average

### Monitoring Dashboards
- **Real-time Metrics**: Grafana dashboards
- **Business Intelligence**: Article processing trends
- **Error Tracking**: Sentry integration
- **Performance Profiling**: APM tools

---

**Architecture designed for scalability, reliability, and maintainability** 🚀
