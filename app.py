"""川小农 — 四川农业大学专属智能校园聊天助手"""

from ui import build_ui
from config import SERVER_HOST, SERVER_PORT, SHARE, CONCURRENCY_LIMIT, QUEUE_MAX_SIZE

if __name__ == "__main__":
    demo = build_ui()
    demo.queue(
        default_concurrency_limit=CONCURRENCY_LIMIT,
        max_size=QUEUE_MAX_SIZE,
    ).launch(
        server_name=SERVER_HOST,
        server_port=SERVER_PORT,
        share=SHARE,
        show_error=True,
    )
