from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Count, F, IntegerField, OuterRef, Q, Subquery, Value
from django.db.models.functions import Coalesce
from django.utils import timezone
from django.http import FileResponse, Http404
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync
from .serializers import ConversationSerializer, MessageSerializer
from apps.messaging.models import Message
from apps.experts.models import Expert
from ..permissions import IsMemberOfAnySharedCTM
from ..experts.serializers import ExpertBasicSerializer


class MessageViewSet(viewsets.ModelViewSet):
    queryset = Message.objects.all().order_by('-timestamp')
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated, IsMemberOfAnySharedCTM]

    def get_queryset(self):
        user = self.request.user
        if not user.is_authenticated or not hasattr(user, 'expert_profile'):
            return Message.objects.none()

        queryset = Message.objects.filter(Q(sender=user) | Q(recipient=user))
        from apps.governance.models import CTM
        from apps.governance.temporary_sc import operational_ctms
        if not (user.is_staff or user.is_superuser):
            queryset = queryset.filter(Q(source_document__isnull=True) | Q(source_document__ctm__in=operational_ctms(CTM.objects.all())))

        source_document_id = self.request.query_params.get('source_document_id')
        if source_document_id:
            queryset = queryset.filter(source_document_id=source_document_id)

        technical = self.request.query_params.get('technical_notes')
        if technical in ('1', 'true'):
            queryset = queryset.filter(is_technical_note=True)

        reunion_id = self.request.query_params.get('reunion_id')
        if reunion_id:
            queryset = queryset.filter(reunion_id=reunion_id)

        participant_id = self.request.query_params.get('participant_id')
        if participant_id:
            queryset = queryset.filter(
                Q(sender_id=participant_id, recipient=user) |
                Q(sender=user, recipient_id=participant_id)
            )

        return queryset.order_by('timestamp')

    @staticmethod
    def _expert_ctm_ids(expert):
        ids = set()
        if getattr(expert, 'ctm_id', None):
            ids.add(expert.ctm_id)
        ids.update(
            expert.governance_affectations
            .filter(ctm__isnull=False)
            .values_list('ctm_id', flat=True)
        )
        return ids

    def perform_create(self, serializer):
        sender = self.request.user
        source = serializer.validated_data.get('source_document')
        if source:
            from apps.governance.temporary_sc import ensure_operational
            from api.v1.permissions import user_ctm_scope
            ensure_operational(source.ctm)
            scope = user_ctm_scope(sender)
            if scope is not None and source.ctm_id not in scope:
                raise permissions.PermissionDenied('Ce document ne relève pas de votre périmètre.')

        if not hasattr(sender, 'expert_profile'):
            raise permissions.PermissionDenied("Seuls les experts peuvent envoyer des messages.")

        recipient = serializer.validated_data.get('recipient')
        if recipient:
            if not hasattr(recipient, 'expert_profile'):
                raise permissions.PermissionDenied("Le destinataire doit être un expert.")

            sender_ctm_ids = self._expert_ctm_ids(sender.expert_profile)
            recipient_ctm_ids = self._expert_ctm_ids(recipient.expert_profile)

            if not sender_ctm_ids.intersection(recipient_ctm_ids):
                raise permissions.PermissionDenied("L'expéditeur et le destinataire doivent appartenir au même CTM.")

        message = serializer.save(sender=sender)

        if recipient:
            # ── Diffusion WebSocket temps réel ────────────────────────────────
            # Envoie le message à TOUS les participants connectés dans la room,
            # qu'ils aient envoyé via REST ou WS. Cela garantit que le
            # destinataire voit le message immédiatement dans ChatScreen.
            try:
                channel_layer = get_channel_layer()
                ids       = sorted([sender.id, recipient.id])
                room_name = f"chat_{ids[0]}_{ids[1]}"
                async_to_sync(channel_layer.group_send)(room_name, {
                    'type':          'chat_message',
                    'id':            message.id,
                    'subject':       message.subject,
                    'content':       message.content,
                    'sender':        sender.id,
                    'sender_name':   sender.get_full_name(),
                    'sender_email':  sender.email,
                    'receiver':      recipient.id,
                    'receiver_name': recipient.get_full_name(),
                    'status':        Message.STATUS_DELIVERED,
                    'is_read':       False,
                    'timestamp':     message.timestamp.isoformat(),
                })
            except Exception:
                # Redis absent ou room vide → le message est quand même en DB
                pass

            # ── Notification push ─────────────────────────────────────────────
            try:
                from apps.mobileapp.models import Notification
                Notification.objects.create(
                    user=recipient,
                    title="Nouveau message",
                    body=f"{sender.get_full_name() or sender.username}: {message.content[:120]}",
                    notification_type="MESSAGE",
                    priority="NORMAL",
                    data={"message_id": message.id, "sender_id": sender.id}
                )
            except Exception:
                pass

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def contacts(self, request):
        """Liste les experts appartenant au même CTM que l'utilisateur actuel."""
        user = request.user
        if not hasattr(user, 'expert_profile'):
            return Response([], status=status.HTTP_200_OK)

        current_ctm_ids = self._expert_ctm_ids(user.expert_profile)
        if not current_ctm_ids:
            return Response([], status=status.HTTP_200_OK)

        shared_ctm_experts = Expert.objects.filter(
            Q(ctm_id__in=current_ctm_ids) |
            Q(governance_affectations__ctm_id__in=current_ctm_ids)
        ).exclude(user=user).distinct()

        serializer = ExpertBasicSerializer(shared_ctm_experts, many=True, context={'request': request})
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def conversations(self, request):
        """Contacts avec leur dernier échange et leur nombre de non-lus."""
        user = request.user
        if not hasattr(user, 'expert_profile'):
            return Response([], status=status.HTTP_200_OK)

        current_ctm_ids = self._expert_ctm_ids(user.expert_profile)
        if not current_ctm_ids:
            return Response([], status=status.HTTP_200_OK)

        last_messages = Message.objects.filter(
            Q(sender=user, recipient_id=OuterRef('user_id')) |
            Q(sender_id=OuterRef('user_id'), recipient=user)
        ).order_by('-timestamp', '-id')
        unread_messages = Message.objects.filter(
            sender_id=OuterRef('user_id'),
            recipient=user,
            is_read=False,
        ).values('sender_id').annotate(total=Count('id')).values('total')

        conversations = Expert.objects.filter(
            Q(ctm_id__in=current_ctm_ids) |
            Q(governance_affectations__ctm_id__in=current_ctm_ids)
        ).exclude(user=user).distinct().select_related('user', 'structure', 'ctm').annotate(
            last_message_id=Subquery(last_messages.values('id')[:1]),
            last_message_content=Subquery(last_messages.values('content')[:1]),
            last_message_sender_id=Subquery(last_messages.values('sender_id')[:1]),
            last_message_timestamp=Subquery(last_messages.values('timestamp')[:1]),
            last_message_is_read=Subquery(last_messages.values('is_read')[:1]),
            last_message_is_clause_share=Subquery(
                last_messages.values('is_clause_share')[:1]
            ),
            last_message_clause_code=Subquery(
                last_messages.values('clause_code')[:1]
            ),
            last_message_clause_excerpt=Subquery(
                last_messages.values('clause_excerpt')[:1]
            ),
            unread_count=Coalesce(
                Subquery(unread_messages[:1], output_field=IntegerField()),
                Value(0),
            ),
        ).order_by(
            F('last_message_timestamp').desc(nulls_last=True),
            'user__last_name',
            'user__first_name',
        )

        serializer = ConversationSerializer(
            conversations,
            many=True,
            context={'request': request},
        )
        return Response(serializer.data)

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def unread_count(self, request):
        """Nombre exact de messages directs non lus."""
        count = Message.objects.filter(recipient=request.user, is_read=False).count()
        return Response({'unread_count': count})

    @action(detail=False, methods=['post'], permission_classes=[permissions.IsAuthenticated])
    def mark_conversation_as_read(self, request):
        """Marquer comme lus les messages reçus d'un participant."""
        participant_id = request.data.get('participant_id')
        if not participant_id:
            return Response({'participant_id': 'Ce champ est requis.'}, status=status.HTTP_400_BAD_REQUEST)
        updated = Message.objects.filter(
            sender_id=participant_id,
            recipient=request.user,
            is_read=False
        ).update(
            is_read=True,
            status=Message.STATUS_READ,
            updated_at=timezone.now(),
        )
        return Response({'marked_read': updated})

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAuthenticated, IsMemberOfAnySharedCTM])
    def mark_as_read(self, request, pk=None):
        """Marque un message comme lu (is_read=True, status='read')."""
        try:
            message = self.get_queryset().get(pk=pk, recipient=request.user)
            message.is_read = True
            message.status = Message.STATUS_READ
            message.save(update_fields=['is_read', 'status', 'updated_at'])
            return Response({'status': 'message marked as read'}, status=status.HTTP_200_OK)
        except Message.DoesNotExist:
            return Response({'detail': 'Message non trouvé ou non autorisé.'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['get'])
    def attachment(self, request, pk=None):
        message = self.get_object()
        if not message.attachment:
            raise Http404
        message.attachment.open('rb')
        response = FileResponse(message.attachment, as_attachment=True, filename=message.attachment_name or message.attachment.name)
        response['Content-Type'] = message.attachment_mime or 'application/octet-stream'
        return response
