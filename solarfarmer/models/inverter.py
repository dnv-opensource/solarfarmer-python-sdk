from __future__ import annotations

from pydantic import Field, model_validator

from ._base import SolarFarmerBaseModel
from .inverter_input import InverterInput
from .layout import Layout


class Inverter(SolarFarmerBaseModel):
    """An inverter with its connected layouts.

    Attributes
    ----------
    inverter_spec_id : str
        Reference to an inverter specification. Must exactly match the
        filename stem of the uploaded OND file (filename without the
        ``.OND`` extension). Example: ``"Sungrow_SG125HV_APP"`` for a
        file named ``Sungrow_SG125HV_APP.OND``.
    inverter_count : int
        Number of identical inverters, >= 1
    layouts : list[Layout] or None
        Layouts connected to this inverter (2D calculations)
    inverter_inputs : list[InverterInput] or None
        Inverter MPPT inputs for 3D calculations. Each entry defines the
        module strings and DC losses for one input
    ac_wiring_ohmic_loss : float
        AC wiring ohmic loss as a fraction, range [0, 1]
    name : str or None
        Optional descriptive name
    """

    inverter_spec_id: str = Field(..., alias="inverterSpecID", min_length=1)
    inverter_count: int = Field(..., ge=1)
    layouts: list[Layout] | None = None
    inverter_inputs: list[InverterInput] | None = None
    ac_wiring_ohmic_loss: float = Field(0.0, ge=0, le=1)
    name: str | None = None

    @model_validator(mode="after")
    def _check_mppt_index_consistency(self) -> Inverter:
        if self.inverter_inputs:
            n_set = sum(i.mppt_index is not None for i in self.inverter_inputs)
            if 0 < n_set < len(self.inverter_inputs):
                raise ValueError(
                    "mppt_index must be set on all inverter_inputs of an inverter or on none of them"
                )
        return self
