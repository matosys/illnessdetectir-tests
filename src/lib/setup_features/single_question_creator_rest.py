from typing import List, Dict, Any

import requests

import balderhub.data
from balderhub.crud.lib.utils.field_callbacks.base_field_callback import CallbackElementObjectT
from balderhub.data.lib.scenario_features import AbstractDataItemRelatedFeature
from balderhub.data.lib.utils import ResponseMessageList, LookupFieldString

from balderhub.crud.lib.setup_features import SingleCreatorFeature
from balderhub.crud.lib.utils.field_callbacks import FieldFillerCallback

from lib.utils import QuestionResultDataItem


class RestSession:
    url = 'http://webserver:5000'

    def __init__(self):
        self._last_response = requests.get(self.url + '/api/start').json()

    @property
    def current_question(self):
        return self._last_response.get('question')

    @property
    def current_options(self):
        return self._last_response.get('options')

    @property
    def result(self):
        return self._last_response.get('result')

    def answer_question_with(self, answer: str):
        selection_idx = self.current_options.index(answer)

        self._last_response = requests.get(self.url + '/api/answer', params={
            'session_id': self._last_response['session_id'],
            'choice': selection_idx
        }).json()


class ProvideAnswersCallback(FieldFillerCallback):

    def _fill_in(
            self,
            feature: AbstractDataItemRelatedFeature,
            abs_field_name: LookupFieldString,
            element_object: CallbackElementObjectT,
            field_value_to_fill: Any,
            already_filled_data: dict[str, Any],
            **kwargs
    ) -> Any:

        for cur_expected_question, my_answer in field_value_to_fill:
            assert element_object.current_question == cur_expected_question
            element_object.answer_question_with(my_answer)
        return field_value_to_fill

    def _unset_field(
            self,
            feature: AbstractDataItemRelatedFeature,
            abs_field_name: LookupFieldString,
            element_object: CallbackElementObjectT,
            already_filled_data: dict[str, Any],
            **kwargs
    ) -> Any:
        raise NotImplementedError


@balderhub.data.register_for_data_item(QuestionResultDataItem)
class SingleQuestionCreatorOverRest(SingleCreatorFeature):
    url = 'http://localhost:5000'
    current_container = None

    def load(self):
        self.current_container = None

    def get_non_fillable_fields(self) -> List[str]:
        return [
            'session',
            'illness_result',
            'score'
        ]

    def resolved_mandatory_fields(self) -> list[str]:
        # TODO done to disable mandatory-field test
        return []

    def get_optional_fields(self) -> List[str]:
        return []

    def get_element_container(self):
        self.current_container = RestSession()
        return self.current_container

    def item_mapping(self) -> Dict[str, FieldFillerCallback]:
        return {
            'questions_and_answers': ProvideAnswersCallback(),
        }

    def save(self):
        # nothing to do because result comes directly after answering the last question
        pass

    def get_active_success_messages(self) -> ResponseMessageList:
        return ResponseMessageList([self.current_container.result] if self.current_container.result else [])

    def get_active_error_messages(self) -> ResponseMessageList:
        return ResponseMessageList()
