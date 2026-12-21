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

from nomad.metainfo import Quantity, SubSection

from .. import BaseProcess
from .annealing import Annealing
from .encapsulation import UVCuring


class NanoImprintBake(Annealing):
    """A bake of the imprinted resist (post-exposure bake or hard bake)."""

    equipment = Quantity(
        type=str,
        description='What the bake is done on or in, e.g. an oven or a hotplate.',
        a_eln=dict(
            component='EnumEditQuantity',
            props=dict(suggestions=['Oven', 'Hotplate']),
        ),
    )


class NanoImprint(BaseProcess):
    """UV nano-imprint: the pattern of a master is pressed into a resist and cured
    with UV light. The result is a textured glass, used as a mold for hot embossing
    or directly as the substrate of rigid cells.

    The resist is spin coated in a separate spin coating step before this one: its
    material is the resist, its solvent the thinner, its annealing the prebake.
    """

    texture_id = Quantity(
        type=str,
        description='ID of the texture: the number of the master that is copied.',
        a_eln=dict(component='StringEditQuantity'),
    )

    textured_glass_id = Quantity(
        type=str,
        description='ID of the textured glass made here. Called mold ID when the '
        'glass is used for hot embossing.',
        a_eln=dict(component='StringEditQuantity'),
    )

    is_resist = Quantity(
        type=bool,
        description='True if the imprinted layer is the resist of the spin coating '
        'step before (the material of that step).',
        a_eln=dict(component='BoolEditQuantity'),
    )

    uv_exposure = SubSection(section_def=UVCuring)

    post_exposure_bake = SubSection(section_def=NanoImprintBake)

    hardbake = SubSection(section_def=NanoImprintBake)

    def normalize(self, archive, logger):
        super().normalize(archive, logger)

        self.method = 'Nano-Imprint'
