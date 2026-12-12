"""Classi client e server corrispondenti ai servizi definiti nel file Protocol Buffers."""
import grpc
import warnings

import portfolio_pb2 as portfolio__pb2

GRPC_GENERATED_VERSION = '1.86.0'
GRPC_VERSION = grpc.__version__
_version_not_supported = False

try:
    from grpc._utilities import first_version_is_lower
    _version_not_supported = first_version_is_lower(GRPC_VERSION, GRPC_GENERATED_VERSION)
except ImportError:
    _version_not_supported = True

if _version_not_supported:
    raise RuntimeError(
        f'Il pacchetto gRPC installato è alla versione {GRPC_VERSION},'
        + ' ma il codice generato in portfolio_pb2_grpc.py richiede'
        + f' grpcio>={GRPC_GENERATED_VERSION}.'
        + f' Aggiornare il modulo gRPC alla versione grpcio>={GRPC_GENERATED_VERSION}'
        + f' oppure utilizzare una versione precedente del codice generato tramite grpcio-tools<={GRPC_VERSION}.'
    )


class PortfolioServiceStub:
    """Commento descrittivo non presente nel file .proto."""

    def __init__(self, channel):
        """Costruttore.

        Argomenti:
            channel: un canale grpc.
        """
        self.ApplyOrder = channel.unary_unary(
                '/portfolio.PortfolioService/ApplyOrder',
                request_serializer=portfolio__pb2.ApplyOrderRequest.SerializeToString,
                response_deserializer=portfolio__pb2.ApplyOrderResponse.FromString,
                _registered_method=True)


class PortfolioServiceServicer:
    """Commento descrittivo non presente nel file .proto."""

    def ApplyOrder(self, request, context):
        """Commento descrittivo non presente nel file .proto."""
        context.set_code(grpc.StatusCode.UNIMPLEMENTED)
        context.set_details('Metodo non implementato')
        raise NotImplementedError('Metodo non implementato')


def add_PortfolioServiceServicer_to_server(servicer, server):
    rpc_method_handlers = {
            'ApplyOrder': grpc.unary_unary_rpc_method_handler(
                    servicer.ApplyOrder,
                    request_deserializer=portfolio__pb2.ApplyOrderRequest.FromString,
                    response_serializer=portfolio__pb2.ApplyOrderResponse.SerializeToString,
            ),
    }
    generic_handler = grpc.method_handlers_generic_handler(
            'portfolio.PortfolioService', rpc_method_handlers)
    server.add_generic_rpc_handlers((generic_handler,))
    server.add_registered_method_handlers('portfolio.PortfolioService', rpc_method_handlers)


class PortfolioService:
    """Commento descrittivo non presente nel file .proto."""

    @staticmethod
    def ApplyOrder(request,
            target,
            options=(),
            channel_credentials=None,
            call_credentials=None,
            insecure=False,
            compression=None,
            wait_for_ready=None,
            timeout=None,
            metadata=None):
        return grpc.experimental.unary_unary(
            request,
            target,
            '/portfolio.PortfolioService/ApplyOrder',
            portfolio__pb2.ApplyOrderRequest.SerializeToString,
            portfolio__pb2.ApplyOrderResponse.FromString,
            options,
            channel_credentials,
            insecure,
            call_credentials,
            compression,
            wait_for_ready,
            timeout,
            metadata,
            _registered_method=True)
