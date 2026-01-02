from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q

from ServiceProvider.models import MainUser
from SuperAdmin.models import SuperAdmin  # Assuming you have a SuperAdmin model
from SupportAndTicket.models import Ticket
from SupportAndTicket.serializers import TicketSerializer
# from utils import send_firebase_notification
from django.core.mail import send_mail
from Notifications.models import Notification
from conf import settings


class CreateTicketAPIView(APIView):
    def post(self, request):
        userId = request.query_params.get('userId')
        serializer = TicketSerializer(data=request.data)

        try:
            user = MainUser.objects.get(pk=userId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found!'}, status=status.HTTP_400_BAD_REQUEST)

        if serializer.is_valid():
            ticket = serializer.save(user=user)

            # Notify the SuperAdmin via Firebase
            super_admin = SuperAdmin.objects.first()  # Assuming there’s at least one SuperAdmin
            if super_admin:
                # send_firebase_notification(super_admin, ticket)
                self.notify_superadmin(ticket, user)

            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def notify_superadmin(self, ticket, user):
        # Fetch all SuperAdmins
        super_admins = SuperAdmin.objects.all()
        
        # Debug: Print all super admin emails
        admin_emails = [admin.email for admin in super_admins if admin.email]
        print('SuperAdmin Emails:', admin_emails)  # Debugging

        if not admin_emails:
            print("No SuperAdmins with valid emails found.")  # Debugging
            return  # Stop execution if no valid emails

        # Create notifications in the database
        notifications = [
            Notification(
                user=admin,
                title="New Support Ticket",
                message=f"A new ticket '{ticket.subject}' has been created.",
                ticket=ticket
            )
            for admin in super_admins
        ]
        Notification.objects.bulk_create(notifications)

        # Send email to all super admins
        subject = "New Support Ticket Created"
        message = (
            f"Hello Super Admin,\n\n"
            f"A new support ticket has been created:\n"
            f"Title: {ticket.subject}\n"
            f"Description: {ticket.description}\n"
            f"Created by: {ticket.user.email}\n"
            f"Priority: {ticket.priority}\n\n"
            f"Please check the admin panel for more details."
        )

        try:
            send_mail(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                admin_emails,  # List of SuperAdmin emails
                fail_silently=False,  # Raise error if email fails
            )
            print("Email sent successfully to SuperAdmins.")
        except Exception as e:
            print(f"Error sending email: {e}")


class UpdateTicket(APIView):
    def put(self, request):
        pk = request.query_params.get('pk')
        ticket = self.get_object(pk, request.user)
        if not ticket:
            return Response({"error": "Not authorized to update this ticket"}, status=status.HTTP_403_FORBIDDEN)

        serializer = TicketSerializer(ticket, data=request.data, partial=True, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class DeleteTicket(APIView):
    def delete(self, request):
        pk = request.query_params.get('pk')
        
        ticket = self.get_object(pk, request.user)
        if not ticket:
            return Response({"error": "Not authorized to delete this ticket"}, status=status.HTTP_403_FORBIDDEN)

        ticket.delete()
        return Response({"message": "Ticket deleted successfully"}, status=status.HTTP_204_NO_CONTENT)


# ✅ Retrieve, Update, Delete a ticket
class FetchTicketById(APIView):
    # permission_classes = [permissions.IsAuthenticated]

    # def get_object(self, pk, user):
    #     """Retrieve a single ticket. Admins can access all, users can access only their own."""
    #     ticket = get_object_or_404(Ticket, pk=pk)
    #     if not user.is_superuser and ticket.user != user:
    #         return None
    #     return ticket

    def post(self, request):
        pk = request.query_params.get('pk')
        
        ticket = self.get_object(pk, request.user)
        if not ticket:
            return Response({"error": "Not authorized to view this ticket"}, status=status.HTTP_403_FORBIDDEN)

        serializer = TicketSerializer(ticket)
        return Response(serializer.data, status=status.HTTP_200_OK)


class FetchAllTickets(APIView):
    def post(self, request):
        userId = request.query_params.get('userId')
        
        page_size = int(request.data.get('page_size', 10))  # Default to 10
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip().lower()
        ticket_status = request.data.get('status')
        priority = request.data.get('priority')
        
        try:
            main_user = MainUser.objects.get(id=userId)
        except MainUser.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Apply filters
        filters = Q()
        if ticket_status:
            filters &= Q(status=ticket_status)
        if priority:
            filters &= Q(priority=priority)
        if search_query:
            filters &= (Q(subject__icontains=search_query) | Q(description__icontains=search_query))
        # try:
        #     superUser = SuperAdmin.objects.all()
        # except SuperAdmin.DoesNotExist:
        #     return Response({'erro': 'Super User not found.'}, status=status.HTTP_400_BAD_REQUEST)
        
        tickets = Ticket.objects.filter(user=main_user).filter(filters)
        
        if page_size == -1:
            serializer = TicketSerializer(tickets, many=True)
            return Response({
                'tickets': serializer.data,
                'total_count': tickets.count(),
                'page': 1,
                'pages': 1
            }, status=status.HTTP_200_OK)
        
        # Paginate tickets
        paginator = Paginator(tickets, page_size)
        total_count = paginator.count
        try:
            paginated_tickets = paginator.page(page)
        except PageNotAnInteger:
            paginated_tickets = paginator.page(1)
            page = 1
        except EmptyPage:
            paginated_tickets = paginator.page(paginator.num_pages)
            page = paginator.num_pages

        serializer = TicketSerializer(paginated_tickets, many=True, context={'user': main_user})
        return Response({
            'tickets': serializer.data,
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class SwitchBoarderStatusesAPIView(APIView):
    def post(self, request):
        ticketId = request.data.get('ticketId')
        mainUserId = request.query_params.get('userId')

        if not mainUserId:
            return Response({'error': 'User ID is required.'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = MainUser.objects.get(id=mainUserId)
        except MainUser.DoesNotexist:
            return Response({'error': 'Invalid User.'}, status=status.HTTP_404_NOT_FOUND)

        try:
            ticket = Ticket.objects.get(pk=ticketId, user=user)
        except Ticket.DoesNotExist:
            return Response({'error': 'Boarder Not found.'}, status=status.HTTP_404_NOT_FOUND)

        serializer = TicketSerializer(ticket, data=request.data, partial=True, context={'user': user})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
