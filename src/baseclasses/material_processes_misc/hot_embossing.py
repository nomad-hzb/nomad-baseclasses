#
# Copyright The NOMAD Authors.
#
# This file is part of NOMAD. See https://nomad-lab.eu for further info.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#

import numpy as np
from nomad.datamodel.data import ArchiveSection
from nomad.metainfo import Quantity, SubSection

from .. import BaseProcess

_TIME_ELN = dict(
    component='NumberEditQuantity',
    defaultDisplayUnit='minute',
    props=dict(minValue=0),
)


class HotEmbossingSettings(ArchiveSection):
    """Settings of the hot press. All values are set on the press, not logged."""

    stack_layers = Quantity(
        type=str,
        description='Layers stacked in the press, from top to bottom, e.g. '
        '"hot press - mold (textured glass) - polymer foil - planar glass with '
        'anti-sticking - silicone - hot press".',
        a_eln=dict(component='StringEditQuantity'),
    )

    holding_temperature = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000146',
            'https://purl.archive.org/tfsco/TFSCO_00002111',
        ],
        type=np.dtype(np.float64),
        unit=('°C'),
        description='Set temperature that the press holds.',
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='°C'),
    )

    heating_time = Quantity(
        type=np.dtype(np.float64),
        unit=('s'),
        description='Set time in which the press reaches the holding temperature.',
        a_eln=_TIME_ELN,
    )

    temperature_holding_time = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000165',
            'https://purl.archive.org/tfsco/TFSCO_00005085',
        ],
        type=np.dtype(np.float64),
        unit=('s'),
        description='Set time for which the holding temperature is held.',
        a_eln=_TIME_ELN,
    )

    holding_oil_pressure = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0001025',
            'https://purl.archive.org/tfsco/TFSCO_00005040',
        ],
        type=np.dtype(np.float64),
        unit=('MPa'),
        description='Set pressure of the hydraulic oil of the press.',
        a_eln=dict(
            component='NumberEditQuantity',
            defaultDisplayUnit='MPa',
            props=dict(minValue=0),
        ),
    )

    pressure_holding_time = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000165',
            'https://purl.archive.org/tfsco/TFSCO_00005085',
        ],
        type=np.dtype(np.float64),
        unit=('s'),
        description='Set time for which the oil pressure is held.',
        a_eln=_TIME_ELN,
    )

    substrate_area = Quantity(
        type=np.dtype(np.float64),
        unit=('cm**2'),
        description='Area of the pressed substrate (foil), e.g. 5 cm x 5 cm.',
        a_eln=dict(
            component='NumberEditQuantity',
            defaultDisplayUnit='cm**2',
            props=dict(minValue=0),
        ),
    )

    piston_area = Quantity(
        type=np.dtype(np.float64),
        unit=('cm**2'),
        description='Area of the hydraulic piston of the press. The press force is '
        'the oil pressure times this area.',
        a_eln=dict(
            component='NumberEditQuantity',
            defaultDisplayUnit='cm**2',
            props=dict(minValue=0),
        ),
    )

    pressure_at_foil = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0001025'],
        type=np.dtype(np.float64),
        unit=('MPa'),
        description='Pressure on the foil. Calculated as holding oil pressure x piston '
        'area / substrate area when all three are given; otherwise as entered.',
        a_eln=dict(
            component='NumberEditQuantity',
            defaultDisplayUnit='MPa',
            props=dict(minValue=0),
        ),
    )

    demolding_temperature = Quantity(
        links=['http://purl.obolibrary.org/obo/PATO_0000146'],
        type=np.dtype(np.float64),
        unit=('°C'),
        description='Temperature at which the mold is taken off the foil.',
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='°C'),
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)

        if (
            self.holding_oil_pressure is not None
            and self.piston_area is not None
            and self.substrate_area is not None
            and self.substrate_area.magnitude > 0
        ):
            self.pressure_at_foil = (
                self.holding_oil_pressure * self.piston_area / self.substrate_area
            ).to('MPa')


class HotEmbossing(BaseProcess):
    """Hot embossing of a polymer foil with a textured glass (the mold).

    The cells cut from one foil share one hot embossing entry. With `foil_id`,
    `mold_id` and `texture_id`, every cell can be traced back to its foil, its mold
    (the textured glass made by nano-imprint) and the texture of the master.
    """

    foil_id = Quantity(
        type=str,
        description='ID of the embossed foil. The cells cut from it share this ID.',
        a_eln=dict(component='StringEditQuantity'),
    )

    mold_id = Quantity(
        type=str,
        description='ID of the textured glass used as the mold, as given in the '
        'nano-imprint that made it (its textured glass ID).',
        a_eln=dict(component='StringEditQuantity'),
    )

    texture_id = Quantity(
        type=str,
        description='ID of the texture: the number of the master the mold was '
        'copied from.',
        a_eln=dict(component='StringEditQuantity'),
    )

    mold_usage_count = Quantity(
        type=np.dtype(np.int64),
        description='How often the mold had been used for hot embossing before this '
        'use. Molds wear out after about 10 uses.',
        a_eln=dict(component='NumberEditQuantity', props=dict(minValue=0)),
    )

    settings = SubSection(section_def=HotEmbossingSettings)

    def normalize(self, archive, logger):
        super().normalize(archive, logger)

        self.method = 'Hot Embossing'
