import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from dotenv import load_dotenv

from services.dalle import DALLEService
from services.image_utils import resize_image, validate_image, image_to_base64
from models.schemas import (
    EditRequest, EditResponse, EditType,
    StyleType, FilterType, StyleInfo, FilterInfo
)

load_dotenv()

app = FastAPI(
    title="Mamovay API",
    description="AI-powered photo editing application",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

dalle_service = DALLEService()


@app.get("/")
async def root():
    return FileResponse("../frontend/index.html")


@app.get("/api/styles")
async def get_styles():
    styles = [
        StyleInfo(id=style, name=style.value.replace("_", " ").title(), description=f"Apply {style.value} style")
        for style in StyleType
    ]
    return {"styles": styles}


@app.get("/api/filters")
async def get_filters():
    filters = [
        FilterInfo(id=filt, name=filt.value.replace("_", " ").title(), description=f"Apply {filt.value} filter")
        for filt in FilterType
    ]
    return {"filters": filters}


@app.post("/api/edit", response_model=EditResponse)
async def edit_image(file: UploadFile = File(...), request: str = EditRequest.__name__):
    try:
        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Invalid image file or file too large")

        resized = resize_image(contents)

        edited_b64 = await dalle_service.remove_background(resized)

        return EditResponse(
            success=True,
            message="Background removed successfully",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/remove-background")
async def remove_background(file: UploadFile = File(...)):
    try:
        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Invalid image file")

        resized = resize_image(contents)
        edited_b64 = await dalle_service.remove_background(resized)

        return EditResponse(
            success=True,
            message="Background removed successfully",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/apply-style")
async def apply_style(
    file: UploadFile = File(...),
    style: StyleType = StyleType.IMPRESSIONIST
):
    try:
        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Invalid image file")

        resized = resize_image(contents)
        style_prompts = dalle_service.get_style_prompts()
        style_prompt = style_prompts.get(style.value, style.value)

        edited_b64 = await dalle_service.apply_style(resized, style_prompt)

        return EditResponse(
            success=True,
            message=f"Style '{style.value}' applied successfully",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/remove-object")
async def remove_object(
    file: UploadFile = File(...),
    object_name: str = "the unwanted object"
):
    try:
        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Invalid image file")

        resized = resize_image(contents)
        edited_b64 = await dalle_service.remove_object(resized, object_name)

        return EditResponse(
            success=True,
            message=f"Object '{object_name}' removed successfully",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/add-object")
async def add_object(
    file: UploadFile = File(...),
    object_description: str = "a beautiful element"
):
    try:
        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Invalid image file")

        resized = resize_image(contents)
        edited_b64 = await dalle_service.add_object(resized, object_description)

        return EditResponse(
            success=True,
            message=f"Object added successfully",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/apply-filter")
async def apply_filter(
    file: UploadFile = File(...),
    filter_type: FilterType = FilterType.BEAUTY
):
    try:
        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Invalid image file")

        resized = resize_image(contents)
        filter_prompts = dalle_service.get_filter_prompts()
        filter_prompt = filter_prompts.get(filter_type.value, filter_type.value)

        edited_b64 = await dalle_service.apply_filter(resized, filter_prompt)

        return EditResponse(
            success=True,
            message=f"Filter '{filter_type.value}' applied successfully",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate")
async def generate_image(
    file: UploadFile = File(...),
    prompt: str = Form(...)
):
    try:
        if not prompt:
            raise HTTPException(status_code=400, detail="Prompt gerekli")

        contents = await file.read()

        if not validate_image(contents):
            raise HTTPException(status_code=400, detail="Geçersiz resim dosyası")

        resized = resize_image(contents)
        edited_b64 = await dalle_service.generate_from_image(resized, prompt)

        return EditResponse(
            success=True,
            message="Görsel başarıyla oluşturuldu",
            image_base64=edited_b64
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


app.mount("/", StaticFiles(directory="../frontend", html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
