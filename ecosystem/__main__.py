import os
import uvicorn
from .connector import create_app

if __name__ == "__main__":
    uvicorn.run(create_app(), host="127.0.0.1", port=int(os.getenv("PORT", "18742")),
                proxy_headers=False, access_log=False, log_level="warning", limit_concurrency=45)
