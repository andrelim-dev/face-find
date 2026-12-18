from fastapi import FastAPI

app = FastAPI(
    title='FaceFind API',
    description='''
        A face-based image search API designed to help users 
        identify and filter images containing a specific person 
        from a collection of images.
    ''',
    version='1.0.0'
)

@app.get('/health')
async def check_health_status():
    return {
        'status': 'healthy'
    }