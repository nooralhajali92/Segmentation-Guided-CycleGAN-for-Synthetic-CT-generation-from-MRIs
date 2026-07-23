from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
import base64
import io
import os

import torch
import torchvision.transforms as transforms
from PIL import Image

from models import Generator

app = FastAPI(title="Syntho-Scan API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

device = "cuda" if torch.cuda.is_available() else "cpu"
MODEL_PATHS = {
    "A2B": os.getenv("MODEL_A2B", "no_seg_best_netG_A2B.pth"),
    "B2A": os.getenv("MODEL_B2A", "no_seg_best_netG_B2A.pth"),
}

transform_pipeline = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
])

netG_A2B = Generator(input_nc=3, output_nc=3).to(device)
netG_B2A = Generator(input_nc=3, output_nc=3).to(device)

missing_weights = [path for path in MODEL_PATHS.values() if not Path(path).exists()]
if missing_weights:
    print(f"Warning: missing model checkpoint(s): {', '.join(missing_weights)}")
else:
    netG_A2B.load_state_dict(torch.load(MODEL_PATHS["A2B"], map_location=device))
    netG_B2A.load_state_dict(torch.load(MODEL_PATHS["B2A"], map_location=device))
    netG_A2B.eval()
    netG_B2A.eval()


def tensor_to_base64(tensor):
    tensor = tensor * 0.5 + 0.5
    image = transforms.ToPILImage()(tensor.squeeze(0).cpu())
    buffered = io.BytesIO()
    image.save(buffered, format="PNG", quality=95)
    return base64.b64encode(buffered.getvalue()).decode("utf-8")


async def read_image_bytes(image: UploadFile | None, request: Request):
    if image is not None:
        return await image.read()

    body = await request.body()
    if not body:
        raise HTTPException(status_code=400, detail="No image bytes were provided.")
    return body


@app.get("/", response_class=HTMLResponse)
async def main():
    file_path = "index.html"
    if not os.path.exists(file_path):
        return HTMLResponse(content="index.html not found", status_code=404)
    with open(file_path, encoding="utf-8") as f:
        return HTMLResponse(content=f.read(), status_code=200)


@app.get("/health")
async def health():
    return JSONResponse(
        status_code=200,
        content={
            "status": "ok",
            "device": device,
            "models_loaded": not missing_weights,
            "missing_checkpoints": missing_weights,
        },
    )


@app.post("/transform/")
async def transform(request: Request, image: UploadFile | None = File(default=None)):
    if missing_weights:
        raise HTTPException(status_code=503, detail="Model checkpoints are missing. Add the trained weights before running inference.")

    image_bytes = await read_image_bytes(image, request)
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_tensor = transform_pipeline(img).unsqueeze(0).to(device)

    with torch.no_grad():
        output_tensor = netG_A2B(img_tensor).to(device)

    return JSONResponse(
        content={
            "input_image": tensor_to_base64(img_tensor),
            "transformed_image": tensor_to_base64(output_tensor),
        }
    )


@app.post("/transform2/")
async def transform2(request: Request, image: UploadFile | None = File(default=None)):
    if missing_weights:
        raise HTTPException(status_code=503, detail="Model checkpoints are missing. Add the trained weights before running inference.")

    image_bytes = await read_image_bytes(image, request)
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    img_tensor = transform_pipeline(img).unsqueeze(0).to(device)

    with torch.no_grad():
        output_tensor = netG_B2A(img_tensor).to(device)

    return JSONResponse(
        content={
            "input_image": tensor_to_base64(img_tensor),
            "transformed_image": tensor_to_base64(output_tensor),
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)