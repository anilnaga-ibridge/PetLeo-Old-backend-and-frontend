from django.urls import path
from SupportAndTicket.views import CreateTicketAPIView, UpdateTicket, DeleteTicket, FetchTicketById, FetchAllTickets


urlpatterns = [
    path('create/', CreateTicketAPIView.as_view(), name='create-ticket'),
    path('update/', UpdateTicket.as_view(), name='update-ticket'),
    path('delete/', DeleteTicket.as_view(), name='delete-ticket'),
    path('fetchById/', FetchTicketById.as_view(), name='fetchById-ticket'),
    path('fetchAll/', FetchAllTickets.as_view(), name='fetchAll-ticket'),
]