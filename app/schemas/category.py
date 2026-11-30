from pydantic import BaseModel

class CategoryCreateSchema(BaseModel):
    name: str

class CategorySchema(BaseModel):
    id: str
    name: str

class CategoryDeleteSchema(BaseModel):
    id: str

class CategoryUpdateSchema(BaseModel):
    name: str

