from django.contrib.auth.mixins import LoginRequiredMixin

from django.shortcuts import redirect

from django.urls import resolve


class OwnerRequiredMixin(LoginRequiredMixin):
    owner_field = 'user'
    def get_queryset(self):
        return super().get_queryset().filter(**{self.owner_field: self.request.user})


class InlineEditMixin(OwnerRequiredMixin):
    edit_param= ''

    def get_parent(self):
        raise NotImplementedError('Subclasses must return the object whose page shows the edit form.')

    def get_anchor(self):
        return ''

    def get_parent_url(self):
        return self.get_parent().get_absolute_url()

    def get_success_url(self):
        return f'{self.get_parent_url()}{self.get_anchor()}'

    def get(self, request, *args, **kwargs):
        self.object = self.get_object()
        return redirect(f'{self.get_parent_url()}?{self.edit_param}={self.object.pk}{self.get_anchor()}')


    def form_invalid(self, form):
        match=resolve(self.get_parent_url())
        view=match.func.view_class(**match.func.view_initkwargs)
        view.setup(self.request, *match.args, **match.kwargs)
        view.object =view.get_object()
        return view.render_to_response(view.get_context_data(edit_form=form))


class OwnerDeleteMixin(OwnerRequiredMixin):
    http_method_names =['post']
