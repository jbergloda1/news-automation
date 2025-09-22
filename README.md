# 📰 News Automation API

Một hệ thống tự động hóa tin tức với AI, bao gồm thu thập RSS, tóm tắt, dịch thuật và tạo nội dung hình ảnh.

## 🚀 Tính năng chính

- **RSS Aggregation**: Thu thập tin tức từ nhiều nguồn RSS uy tín
- **AI Summarization**: Tóm tắt bài viết bằng BART model
- **Translation**: Dịch tự động từ tiếng Anh sang tiếng Việt
- **Image Processing**: Xử lý hình ảnh và tạo nội dung TikTok-ready
- **RESTful API**: API đầy đủ với documentation tự động
- **Background Processing**: Xử lý nền với worker riêng biệt
- **Database**: PostgreSQL với SQLAlchemy ORM
- **Docker**: Containerized deployment

## 🏗️ Kiến trúc hệ thống

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   RSS Sources   │───▶│   FastAPI API   │───▶│   PostgreSQL    │
│                 │    │                 │    │                 │
│ • BBC World     │    │ • RESTful API   │    │ • Articles      │
│ • Reuters       │    │ • Swagger Docs  │    │ • RSS Sources   │
│ • Al Jazeera    │    │ • Authentication│    │ • Jobs          │
│ • AP News       │    │                 │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │ Background      │
                       │ Worker          │
                       │                 │
                       │ • RSS Fetching  │
                       │ • AI Processing │
                       │ • Image Gen     │
                       └─────────────────┘
```

## 📁 Cấu trúc dự án

```
news-automation/
├── app/
│   ├── api/                    # API routes
│   │   └── v1/
│   │       ├── endpoints/      # API endpoints
│   │       └── api.py         # Router configuration
│   ├── core/                  # Core functionality
│   │   ├── config.py         # Configuration
│   │   └── database.py       # Database setup
│   ├── models/                # Database models
│   │   ├── article.py
│   │   ├── rss_source.py
│   │   └── processing_job.py
│   ├── schemas/               # Pydantic schemas
│   │   ├── article.py
│   │   ├── rss_source.py
│   │   └── processing_job.py
│   ├── services/              # Business logic
│   │   ├── rss_service.py
│   │   ├── ai_service.py
│   │   ├── image_service.py
│   │   └── article_service.py
│   └── main.py               # FastAPI app
├── scripts/                   # Utility scripts
│   ├── init_db.py           # Database initialization
│   └── run_worker.py        # Background worker
├── alembic/                  # Database migrations
├── docker-compose.yml       # Docker setup
├── Dockerfile              # Container definition
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## 🛠️ Cài đặt và chạy

### 1. Clone repository

```bash
git clone <repository-url>
cd news-automation
```

### 2. Cài đặt dependencies

```bash
# Development (full features)
pip install -r requirements.txt

# Development với testing tools
pip install -r requirements-dev.txt

# Production minimal
pip install -r requirements-min.txt
```

### 3. Cấu hình environment

```bash
cp env.example .env
# Chỉnh sửa .env với thông tin của bạn
```

### 4. Chạy với Docker (Khuyến nghị)

```bash
# Khởi động tất cả services
docker-compose up -d

# Xem logs
docker-compose logs -f

# Dừng services
docker-compose down
```

### 5. Chạy thủ công

```bash
# Khởi tạo database
python scripts/init_db.py

# Chạy API server
uvicorn app.main:app --reload

# Chạy background worker (terminal khác)
python scripts/run_worker.py
```

## 📚 API Documentation

Sau khi chạy server, truy cập:

- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **API Root**: http://localhost:8000/

### Các endpoints chính:

#### Articles
- `GET /api/v1/articles/` - Lấy danh sách bài viết
- `GET /api/v1/articles/{id}` - Lấy bài viết theo ID
- `POST /api/v1/articles/fetch` - Thu thập và xử lý bài viết mới
- `GET /api/v1/articles/stats/summary` - Thống kê bài viết

#### RSS Sources
- `GET /api/v1/rss-sources/` - Quản lý nguồn RSS
- `POST /api/v1/rss-sources/` - Thêm nguồn RSS mới
- `PUT /api/v1/rss-sources/{id}` - Cập nhật nguồn RSS
- `DELETE /api/v1/rss-sources/{id}` - Xóa nguồn RSS

## 🔧 Cấu hình

### Environment Variables

```bash
# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/news_automation
DATABASE_URL_ASYNC=postgresql+asyncpg://user:pass@localhost:5432/news_automation

# API
API_V1_STR=/api/v1
PROJECT_NAME=News Automation API
DEBUG=True

# RSS
RSS_UPDATE_INTERVAL=1800  # 30 minutes
MAX_ARTICLES_PER_SOURCE=5
MAX_TOTAL_ARTICLES=20

# AI Models
SUMMARIZATION_MODEL=facebook/bart-large-cnn
TRANSLATION_MODEL=facebook/mbart-large-50-many-to-many-mmt

# Image Processing
TIKTOK_WIDTH=1080
TIKTOK_HEIGHT=1920
IMAGE_QUALITY=95
```

## 🤖 AI Models

Hệ thống sử dụng các model AI sau:

- **Summarization**: `facebook/bart-large-cnn` - Tóm tắt bài viết
- **Translation**: `facebook/mbart-large-50-many-to-many-mmt` - Dịch EN → VI

## 📊 Monitoring

### Health Check
```bash
curl http://localhost:8000/health
```

### Logs
```bash
# Docker logs
docker-compose logs -f api
docker-compose logs -f worker

# Application logs
tail -f logs/app.log
```

## 🚀 Production Deployment

### 1. Environment Setup
```bash
# Production environment variables
export DEBUG=False
export DATABASE_URL=postgresql://user:pass@prod-db:5432/news_automation
export SECRET_KEY=your-secret-key
```

### 2. Database Migration
```bash
# Run migrations
alembic upgrade head
```

### 3. Deploy with Docker
```bash
# Build production image
docker build -t news-automation:latest .

# Run with production config
docker-compose -f docker-compose.prod.yml up -d
```

## 🔍 Troubleshooting

### Common Issues

1. **Database Connection Error**
   ```bash
   # Check database status
   docker-compose ps db
   
   # Check logs
   docker-compose logs db
   ```

2. **AI Model Loading Error**
   ```bash
   # Check HuggingFace token
   echo $HUGGINGFACE_API_TOKEN
   
   # Check model availability
   python -c "from transformers import pipeline; print('OK')"
   ```

3. **RSS Fetching Error**
   ```bash
   # Test RSS source
   curl -I "http://feeds.bbci.co.uk/news/world/rss.xml"
   ```

## 📈 Performance

### Optimization Tips

1. **Database Indexing**: Đã tối ưu các index cho queries thường dùng
2. **Caching**: Sử dụng Redis cho caching (tùy chọn)
3. **Async Processing**: Tất cả I/O operations đều async
4. **Connection Pooling**: Database connection pooling
5. **Image Optimization**: Tối ưu kích thước và chất lượng ảnh

## 🤝 Contributing

1. Fork repository
2. Tạo feature branch: `git checkout -b feature/new-feature`
3. Commit changes: `git commit -am 'Add new feature'`
4. Push branch: `git push origin feature/new-feature`
5. Tạo Pull Request

## 📄 License

MIT License - xem file [LICENSE](LICENSE) để biết thêm chi tiết.

## 📞 Support

Nếu gặp vấn đề, vui lòng tạo issue trên GitHub hoặc liên hệ team phát triển.

---

**Made with ❤️ by News Automation Team**
