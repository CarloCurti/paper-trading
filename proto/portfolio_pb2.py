"""Codice Protocol Buffers generato automaticamente."""
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import runtime_version as _runtime_version
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
_runtime_version.ValidateProtobufRuntimeVersion(
    _runtime_version.Domain.PUBLIC,
    7,
    35,
    1,
    '',
    'portfolio.proto'
)

_sym_db = _symbol_database.Default()




DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n\x0fportfolio.proto\x12\tportfolio\"\x87\x01\n\x11\x41pplyOrderRequest\x12\x10\n\x08order_id\x18\x01 \x01(\t\x12\r\n\x05\x65mail\x18\x02 \x01(\t\x12\x0e\n\x06symbol\x18\x03 \x01(\t\x12\x0c\n\x04side\x18\x04 \x01(\t\x12\x10\n\x08quantity\x18\x05 \x01(\x05\x12\r\n\x05price\x18\x06 \x01(\x01\x12\x12\n\norder_date\x18\x07 \x01(\t\"^\n\x12\x41pplyOrderResponse\x12\x0f\n\x07success\x18\x01 \x01(\x08\x12\x0f\n\x07message\x18\x02 \x01(\t\x12\x10\n\x08new_cash\x18\x03 \x01(\x01\x12\x14\n\x0cnew_quantity\x18\x04 \x01(\x05\x32]\n\x10PortfolioService\x12I\n\nApplyOrder\x12\x1c.portfolio.ApplyOrderRequest\x1a\x1d.portfolio.ApplyOrderResponseb\x06proto3')

_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'portfolio_pb2', _globals)
if not _descriptor._USE_C_DESCRIPTORS:
  DESCRIPTOR._loaded_options = None
  _globals['_APPLYORDERREQUEST']._serialized_start=31
  _globals['_APPLYORDERREQUEST']._serialized_end=166
  _globals['_APPLYORDERRESPONSE']._serialized_start=168
  _globals['_APPLYORDERRESPONSE']._serialized_end=262
  _globals['_PORTFOLIOSERVICE']._serialized_start=264
  _globals['_PORTFOLIOSERVICE']._serialized_end=357
