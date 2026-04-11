"""
Portfolio API - Schemas base
Shared Pydantic v2 config applied to all schemas via inheritance.
"""

from pydantic import BaseModel, ConfigDict


class AppSchema(BaseModel):
    """
    Base schema for all API schemas.
    - from_attributes=True  → allows building schemas from ORM model instances
                               (replaces orm_mode=True from Pydantic v1)
    - populate_by_name=True → allows using both field name and alias
    """

    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )