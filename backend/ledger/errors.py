from rest_framework.views import exception_handler as drf_exception_handler

def first_message(value):
    if isinstance(value, dict):
        for field, details in value.items():
            message = first_message(details)
            if message:
                return f'{field}: {message}' if field not in ('detail', 'non_field_errors') else message
    if isinstance(value, list):
        for entry in value:
            message = first_message(entry)
            if message:
                return message
    return str(value) if value else ''

def exception_handler(exc, context):
    response = drf_exception_handler(exc, context)
    if response is not None:
        response.data = {'message': first_message(response.data) or 'Не удалось выполнить запрос.'}
    return response
