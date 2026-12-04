from django import forms
from .models import Comment


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('content',)

class CommentEditForm(CommentForm):
    post_title= forms.CharField(
        label='Comment on',
        required=False,
        disabled=True,
        widget=forms.TextInput(attrs={'class': 'form-control'}),
    )

    field_order = ['post_title', 'content']

    class Meta(CommentForm.Meta):
        labels = {'content': 'Your comment'}
        widgets = {
            'content': forms.Textarea(attrs={'class': 'form-control4', 'rows': 3, 'placeholder': 'Write your comment'}),
        }
        error_messages = {'content': {'required': 'Please write a comment.'}}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['post_title'].initial = self.instance.post.title
