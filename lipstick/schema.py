import typing

import pydantic

import lipstick.units

DataSize = typing.Annotated[
    int, pydantic.BeforeValidator(lipstick.units.parse_size), pydantic.Field(gt=0)
]

Bandwidth = typing.Annotated[
    int, pydantic.BeforeValidator(lipstick.units.parse_bandwidth), pydantic.Field(gt=0)
]


class DataType(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="forbid")

    size: DataSize


class Interconnect(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="forbid")

    source: str
    destination: str
    bandwidth: Bandwidth
    bidirectional: typing.Optional[bool] = False


class Implementation(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="forbid")

    device: str
    throughput: float


class Algorithm(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="forbid")

    in_type: str
    out_type: str
    implementations: typing.List[Implementation]


class DataTypeDevice(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="forbid")

    type_: str = pydantic.Field(alias="type")
    device: str


class TaskGraph(pydantic.BaseModel):
    model_config = pydantic.ConfigDict(extra="forbid")

    datatypes: typing.Dict[str, DataType]
    devices: typing.List[str]
    interconnects: typing.List[Interconnect]
    algorithms: typing.Dict[str, Algorithm]
    source: typing.Union[str, DataTypeDevice]
    sink: typing.Union[str, DataTypeDevice]

    @pydantic.model_validator(mode="after")
    def datatype_names_valid(self):
        types = self.datatypes.keys()
        devices = self.devices

        for i in self.interconnects:
            if i.source not in devices:
                raise ValueError(
                    'Interconnect source device "%s" does not exist.' % (i.source)
                )

            if i.destination not in devices:
                raise ValueError(
                    'Interconnect destination device "%s" does not exist.'
                    % (i.destination)
                )

        for a in self.algorithms.values():
            if a.in_type not in types:
                raise ValueError(
                    'Algorithm input type "%s" does not exist.' % (a.in_type)
                )

            if a.out_type not in types:
                raise ValueError(
                    'Algorithm output type "%s" does not exist.' % (a.out_type)
                )

        if isinstance(self.source, str):
            if self.source not in types:
                raise ValueError('Source type "%s" does not exist.' % (self.source))
        elif isinstance(self.source, DataTypeDevice):
            if self.source.type_ not in types:
                raise ValueError(
                    'Source type "%s" does not exist.' % (self.source.type_)
                )
            if self.source.device not in devices:
                raise ValueError(
                    'Source device "%s" does not exist.' % (self.source.device)
                )
        else:
            raise ValueError("Source is of unknwon type %s." % str(type(self.source)))

        if isinstance(self.sink, str):
            if self.sink not in types:
                raise ValueError('Sink type "%s" does not exist.' % (self.sink))
        elif isinstance(self.sink, DataTypeDevice):
            if self.sink.type_ not in types:
                raise ValueError('Sink type "%s" does not exist.' % (self.sink.type_))
            if self.sink.device not in devices:
                raise ValueError(
                    'Sink device "%s" does not exist.' % (self.sink.device)
                )
        else:
            raise ValueError("Sink is of unknwon type %s." % str(type(self.sink)))

        return self
