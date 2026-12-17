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

from .annealing import Annealing, IRAnnealing, ThermalAnnealing
from .anti_sticking import AntiSticking
from .cleaning import (
    Cleaning,
    CoronaCleaning,
    PlasmaCleaning,
    SolutionCleaning,
    UVCleaning,
)
from .encapsulation import (
    AdhesiveApplication,
    BarrierFoilLamination,
    Encapsulation,
    UVCuring,
)
from .hot_embossing import HotEmbossing, HotEmbossingSettings
from .lamination import Lamination, LaminationSettings
from .laser_scribing import LaserScribing
from .nano_imprint import NanoImprint, NanoImprintBake
from .quenching import (
    AirKnifeGasQuenching,
    AntiSolventQuenching,
    GasFlowAssistedVacuumDrying,
    GasQuenching,
    GasQuenchingWithNozzle,
    Quenching,
    SpinCoatingAntiSolvent,
    SpinCoatingGasQuenching,
    VacuumQuenching,
)
from .sintering import Sintering
from .storage import Storage
