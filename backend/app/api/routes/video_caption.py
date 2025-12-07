"""WebSocket endpoint for video captioning with Moondream."""

import json
from datetime import datetime

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.log_config import logger
from app.core.moondream_processor import moondream_processor

router = APIRouter()


@router.websocket("/ws/video-caption")
async def video_caption_endpoint(websocket: WebSocket):
    """WebSocket endpoint for video frame captioning.

    Receives video frames (base64 JPEG) and returns Moondream captions.

    Message format (incoming):
        {"type": "image", "image": "<base64 jpeg>"}
        or Ray-Ban format:
        {"image": "data:image/jpeg;base64,<base64>", "processor": 0}

    Message format (outgoing):
        {"type": "moondream_caption", "timestamp": "...", "description": "...", "frame_number": N}
    """
    await websocket.accept()
    logger.info("Video caption WebSocket connected")

    try:
        while True:
            data = await websocket.receive_text()

            # Log raw message for debugging Ray-Ban format
            logger.debug(f"Raw message length: {len(data)} chars")
            logger.debug(f"Raw message preview: {data[:200]}...")

            msg = json.loads(data)

            # Log message structure to understand Ray-Ban format
            logger.info(f"Message keys: {list(msg.keys())}")
            if "image" in msg:
                img_data = msg["image"]
                logger.info(f"Image field type: {type(img_data).__name__}, length: {len(img_data) if isinstance(img_data, str) else 'N/A'}")
                logger.info(f"Image prefix: {img_data[:50] if isinstance(img_data, str) else img_data}...")
            if "processor" in msg:
                logger.info(f"Processor ID: {msg['processor']}")
            if "type" in msg:
                logger.info(f"Message type: {msg['type']}")

            # Accept both formats: {"type": "image", ...} or {"image": ..., "processor": ...}
            if "image" in msg:
                image_b64 = msg.get("image")
                if not image_b64:
                    continue

                # Strip data URL prefix if present (Ray-Ban format)
                # Format: "data:image/jpeg;base64,/9j/4AAQ..."
                if image_b64.startswith("data:"):
                    image_b64 = image_b64.split(",", 1)[1] if "," in image_b64 else image_b64

                # Process with Moondream
                result = await moondream_processor.process_frame(image_b64)

                if result:
                    await websocket.send_text(json.dumps({
                        "type": "moondream_caption",
                        "timestamp": result["timestamp"],
                        "description": result["description"],
                        "frame_number": result["frame_number"],
                    }))
                    logger.info(
                        f"[Moondream] #{result['frame_number']} | {result['description'][:50]}..."
                    )

    except WebSocketDisconnect:
        logger.info("Video caption WebSocket disconnected")
    except Exception as e:
        logger.error(f"Video caption error: {e}")
    finally:
        logger.info("Video caption WebSocket closed")
