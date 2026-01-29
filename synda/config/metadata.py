from typing import Annotated, Literal

from pydantic import BaseModel, Field, TypeAdapter
from sqlmodel import Session

from synda.config.step import Step
from synda.model.run import Run
from synda.model.step import Step as StepModel
from synda.pipeline.executor import Executor


class WordPositionParameters(BaseModel):
    matches: dict[str, str] = Field(
        description="A dictionary with 'key' = LABEl and 'value' = string to match"
    )


class RegexpParameters(BaseModel): 
    """
    We are creating a class named RegexpParameters which is a new kind of object.
    This class is inheriting from 'BaseModel' which comes from the Pydantic library. 
    Inheriting from the class allow use to be 'data-aware' because types are being checked (e.g 'age must be a valid integer')
    Moreover BaseModel can smartly convert data when it's safe to do so : (e.g str "25" -> int 25).

    Then we define 'matches: dict[str, str]'. This is a variable which must be a dictionary where keys and values must be string (e.g key ='PHONE_NUMBER' ad value=\d{3}-\d{3}-\d{4}')
    We are also addind a 'Field' which adds metadata (information about the information), describing what is this dictionary for.

    """
    matches: dict[str, str] = Field( 
        description="A dictionary with 'key' = LABEL and 'value' = regex pattern",
    )


class WordPosition(Step):
    type: str = "metadata"
    method: Literal["word-position"]
    parameters: WordPositionParameters

    def get_executor(
        self, session: Session, run: Run, step_model: StepModel
    ) -> Executor:
        from synda.pipeline.metadata import WordPosition

        return WordPosition(session, run, step_model)

class Regexp(Step):
    """
    We are creating a new class named 'Regexp'. It is inheriting from 'Step'. 
    This gives it access to universal properties like 'name' to make it compatible with the rest of Synda.

    Then we define a 'tag' which is a tag required by Synda. We define this tag as "metadata" which tells Synda
    to put this step in the "Metadata Department" alongside 'word-position'. 

    method : Literal["regexp"] -> method is the unique name the user will type in their YAML file, Literal["regexp"] is a strict rule which means the name must exactly be the string "regexp".
    
    parameters: RegexpParameters -> For the 'regexp' method use the RegexpParameters

    get_executor is a method which acts as a connector. self, session, run and step_model are context variables which are being passed to the "worker" (i.e the Executor)

    Inside this get_executor method, we are using a "lazy" import to prevent circular imports so that we make sure to look for the worker only when we actually need it
    """
    type: str = "metadata"
    method: Literal["regexp"]
    parameters: RegexpParameters 

    def get_executor(
        self, session: Session, run: Run, step_model: StepModel
    ) -> Executor :
        from synda.pipeline.metadata import Regexp 
        return Regexp(session, run, step_model)

Metadata = Annotated[WordPosition | Regexp, Field(discriminator="method")] # here we are adding 'Regexp' as a possible tool for 'Metadata'

metadata_adapter = TypeAdapter(Metadata)
