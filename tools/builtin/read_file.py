# The parameter are going to be pydantic base model 
from pydantic import BaseModel, Field

# This will goona extend BaseModel
class ReadFileParameters(BaseModel):
    
    path:str = Field()
    
    