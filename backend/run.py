"""
运行FastAPI服务器的脚本
"""
import uvicorn

if __name__ == "__main__":
    print("""
    {'='*60}
    🚀 启动 AI Marketing Platform API
    {'='*60}
    📖 API文档: http://localhost:8000/docs
    🔧 ReDoc: http://localhost:8000/redoc
    🏥 健康检查: http://localhost:8000/health
    📊 API端点:
       - POST /api/v1/generation/generate
       - POST /api/v1/generation/generate-advertisement
    {'='*60}
    """)

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
