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

import json

import numpy as np
from nomad.datamodel.metainfo.plot import PlotlyFigure, PlotSection
from nomad.metainfo import Quantity, Reference

from baseclasses.helper.plotly_plots import make_multi_quantity_plot, make_oxygen_plot

from .. import BaseMeasurement
from .cesample import ElectroChemicalSetup, Environment
from .potentiostat_measurement import PotentiostatMeasurement


class PhaseFluorometryOxygen(BaseMeasurement, PlotSection):
    data_file = Quantity(
        type=str,
        a_eln=dict(component='FileEditQuantity'),
        a_browser=dict(adaptor='RawFileAdaptor'),
    )

    electro_chemistry_measurement = Quantity(
        type=Reference(PotentiostatMeasurement.m_def),
        a_eln=dict(component='ReferenceEditQuantity'),
    )

    environment = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007223'],
        type=Reference(Environment.m_def),
        a_eln=dict(component='ReferenceEditQuantity'),
    )

    setup = Quantity(
        links=['https://w3id.org/nfdi4cat/voc4cat_0007230'],
        type=Reference(ElectroChemicalSetup.m_def),
        a_eln=dict(component='ReferenceEditQuantity'),
    )

    time = Quantity(type=np.dtype(np.float64), shape=['*'], unit='minute')

    oxygen = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='umol/L',
    )

    temperature = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='°C',
    )

    phase = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='degree',
    )

    pressure = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
        unit='hPa',
    )

    amplitude = Quantity(
        type=np.dtype(np.float64),
        shape=['n_values'],
    )

    def plot_groups(self):
        """
        Groups of quantities that are plotted together over the time, as list of
        (label, {name: quantity}).
        """
        return [
            ('Oxygen', {'Oxygen': self.oxygen}),
            ('Temperature', {'Temperature': self.temperature}),
            ('Phase', {'Phase': self.phase}),
            ('Pressure', {'Pressure': self.pressure}),
            ('Amplitude', {'Amplitude': self.amplitude}),
        ]

    def make_figures(self):
        figures = []
        for label, quantities in self.plot_groups():
            fig = make_multi_quantity_plot(label, self.time, 'Time', quantities)
            if fig.data:
                figures.append(
                    PlotlyFigure(label=label, figure=json.loads(fig.to_json()))
                )
        return figures

    def normalize(self, archive, logger):
        self.method = 'Phase Fluorometry'
        super().normalize(archive, logger)
        self.figures = self.make_figures()
        self.figures.append(
            PlotlyFigure(
                label='Oxygen over Time',
                figure=json.loads(make_oxygen_plot(self.time, self.oxygen).to_json()),
            )
        )
