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
from nomad.metainfo import Quantity, SubSection

from .. import BaseProcess, PubChemPureSubstanceSectionCustom


class AntiSticking(BaseProcess):
    """Anti-sticking (release) coating of a sample or of a textured glass used as a
    mold, so that it comes off easily after nano-imprint or hot embossing.

    A treated mold is itself a sample (of the batch in which it was made), so this
    process always points to its samples.
    """

    material = SubSection(
        section_def=PubChemPureSubstanceSectionCustom,
        description='The anti-sticking agent, e.g. '
        'trichloro(1H,1H,2H,2H-perfluorooctyl)silane.',
    )

    application_method = Quantity(
        type=str,
        description='How the agent is applied, e.g. as vapour.',
        a_eln=dict(
            component='EnumEditQuantity',
            props=dict(suggestions=['Vapour', 'Dip coating', 'Spin coating', 'Spray']),
        ),
    )

    temperature = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000146',
            'https://purl.archive.org/tfsco/TFSCO_00002111',
        ],
        type=np.dtype(np.float64),
        unit=('°C'),
        description='Set temperature of the bake after applying the agent.',
        a_eln=dict(component='NumberEditQuantity', defaultDisplayUnit='°C'),
    )

    time = Quantity(
        links=[
            'http://purl.obolibrary.org/obo/PATO_0000165',
            'https://purl.archive.org/tfsco/TFSCO_00005085',
        ],
        type=np.dtype(np.float64),
        unit=('s'),
        description='Set duration of the bake after applying the agent.',
        a_eln=dict(
            component='NumberEditQuantity',
            defaultDisplayUnit='minute',
            props=dict(minValue=0),
        ),
    )

    def normalize(self, archive, logger):
        super().normalize(archive, logger)

        self.method = 'Anti-Sticking'
