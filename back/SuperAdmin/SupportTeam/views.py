from SupportAndTicket.models import Ticket
from SupportAndTicket.serializers import TicketSerializer
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
# from Notifications.models import FirebaseToken
# from conf.firebase import send_push_notification
from SuperAdmin.models import SuperAdmin 
from django.core.mail import send_mail
from conf import settings
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.db.models import Q
from rest_framework.permissions import AllowAny, IsAuthenticated
# from rest_framework.pagination import PageNumberPagination


class FetchAllTicketsAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        # Extract request parameters
        page_size = int(request.data.get('page_size', 10))  # Default to 10
        page = int(request.data.get('page', 1))
        search_query = request.data.get('q', '').strip().lower()
        ticket_status = request.data.get('status')
        priority = request.data.get('priority')
        plan = request.data.get('plan')
        user_role = request.data.get('user_role')
        is_superadmin = bool(request.data.get('is_superuser'))  # Convert to boolean
        super_email = request.data.get('super_email')


        # Verify SuperAdmin
        try:
            superadmin = SuperAdmin.objects.get(email=super_email)
        except SuperAdmin.DoesNotExist:
            return Response({'error': 'SuperAdmin does not exist'}, status=status.HTTP_404_NOT_FOUND)

        if not is_superadmin:
            return Response(
                {"message": "You are not authorized to perform this action"},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Apply filters
        filters = Q()
        if ticket_status:
            filters &= Q(status=ticket_status)
        if priority:
            filters &= Q(priority=priority)
        if plan:
            filters &= Q(plan=plan)
        if user_role:
            filters &= Q(user__role=user_role)
        if search_query:
            filters &= (Q(subject__icontains=search_query) | Q(description__icontains=search_query))

        # Fetch filtered tickets (optimize queries)
        tickets = Ticket.objects.filter(filters).select_related('user').order_by('-created_at')

        # If page_size == -1, return all tickets without pagination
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

        serializer = TicketSerializer(paginated_tickets, many=True)

        return Response({
            'tickets': serializer.data,
            'total_count': total_count,
            'page': page,
            'pages': paginator.num_pages
        }, status=status.HTTP_200_OK)


class SwitchStatusAPIView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        ticket_id = request.query_params.get('ticketId')
        new_status = request.data.get('status')
        is_superadmin = request.data.get('is_superuser')
        super_email = request.data.get('super_email')

        # Validate SuperAdmin
        try:
            superadmin = SuperAdmin.objects.get(email=super_email)
        except SuperAdmin.DoesNotExist:
            return Response({'error': 'SuperAdmin does not exist'}, status=status.HTTP_404_NOT_FOUND)
        
        if not is_superadmin:
            return Response(
                {"message": "You are not authorized to perform this action"},
                status=status.HTTP_403_FORBIDDEN,
            )
        
        # Validate Ticket
        try:
            ticket = Ticket.objects.get(id=ticket_id)
        except Ticket.DoesNotExist:
            return Response({'error': 'Ticket does not exist'}, status=status.HTTP_404_NOT_FOUND)

        # Update Ticket Status
        old_status = ticket.status  # Store previous status
        ticket.status = new_status
        ticket.save()

        # Notify the user who created the ticket
        self.notify_user(ticket, old_status, new_status)

        return Response({'message': 'Ticket status updated successfully'}, status=status.HTTP_200_OK)

    def notify_user(self, ticket, old_status, new_status):
        user = ticket.user  # Get the MainUser who created the ticket

        # Fetch Firebase token
        # firebase_token = FirebaseToken.objects.filter(user=user).first()

        # if not firebase_token or not firebase_token.token:
        #     print(f"⚠️ No valid Firebase token found for {user.email}")
        #     return  # Exit if no valid token

        # print(f"✅ Sending Firebase notification to {user.email}, Token: {firebase_token.token}")

        # Prepare notification message
        notification_title = "Ticket Status Updated"
        notification_body = f"Your ticket '{ticket.subject}' has changed from {old_status} to {new_status}."

        # try:
        #     send_push_notification(
        #         token=firebase_token.token,
        #         title=notification_title,
        #         body=notification_body,
        #         data={"ticket_id": str(ticket.id), "status": new_status}
        #     )
        #     print("✅ Firebase notification sent successfully.")
        # except Exception as e:
        #     print(f"❌ Error sending Firebase notification: {e}")


        # Send Email Notification
        subject = "Your Support Ticket Status Updated"
        email_message = (
            f"Hello {user.fullName},\n\n"
            f"We wanted to inform you that your support ticket has been updated:\n\n"
            f"Title: {ticket.subject}\n"
            f"Previous Status: {old_status.replace('_', ' ').title()}\n"  # Properly formatted
            f"New Status: {new_status.replace('_', ' ').title()}\n\n"  # Properly formatted
            f"Please check your account for more details.\n\n"
            f"Best regards,\n"
            f"Support Team"
        )

        try:
            send_mail(
                subject,
                email_message,
                settings.EMAIL_HOST_USER,  # Use system email as sender
                [user.email],  # Send email to the MainUser
                fail_silently=False,
            )
            print(f"Email sent successfully to {user.email}")
        except Exception as e:
            print(f"Error sending email: {e}")
