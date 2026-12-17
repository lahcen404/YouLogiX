import logging

from app.modules.clients.repository import ClientRepository
from app.modules.clients.mapper import to_response
from app.modules.clients.schemas import (ClientCreate,ClientUpdate,ClientResponse)
from app.core.pagination import PaginationParams

from app.core.exceptions import (ConflictException,NotFoundException)


logger = logging.getLogger(__name__)

class ClientService:
    
    def __init__(self,repository: ClientRepository):
        self.repository = repository


    # Create Client

    def create_client(self, client_data: ClientCreate) -> ClientResponse:

        exist_client = self.repository.get_by_email(client_data.email)

        if exist_client:
            raise ConflictException("A client with this Email alreadt exists")

        client = self.repository.create(client_data.model_dump())

        logger.info("Client created successfully : ID=%s ", client.id)

        return to_response(client)

    # Get Client

    def get_client(self, client_id: int) -> ClientResponse:

        client = self.repository.get_by_id(client_id)

        if not client:
            raise NotFoundException("Client not found")

        return to_response(client)

    # Get all clients
    def get_all_clients(self,pagination: PaginationParams) -> list[ClientResponse]:
       
        clients= self.repository.get_all(
            offset=pagination.offset,
            limit=pagination.page_size,
            sort_order=pagination.sort_order
        )

        return [to_response(client) for client in clients]


    # Update Client

    def update_client(self, client_id: int , client_data: ClientUpdate) -> ClientResponse:

        client = self.repository.get_by_id(client_id)

        if not client:
            raise NotFoundException("Client not found")

        updated_client = self.repository.update(client,client_data.model_dump(exclude_unset=True))

        logger.info("Client updated successfully: ID=%s", client_id)

        return to_response(updated_client)

    
    # Delete Client

    def delete_client(self, client_id: int) -> None:

        client = self.repository.get_by_id(client_id)

        if not client:
            raise NotFoundException("Client not found")
            

        self.repository.delete(client)
        logger.info("Client deleted sucessfully : ID=%s", client_id)