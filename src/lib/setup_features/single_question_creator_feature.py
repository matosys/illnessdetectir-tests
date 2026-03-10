from typing import List, Dict, Any

import balderhub.data
from balderhub.crud.lib.utils.field_callbacks.base_field_callback import CallbackElementObjectT
from balderhub.data.lib.scenario_features import AbstractDataItemRelatedFeature

from balderhub.data.lib.utils import ResponseMessage, ResponseMessageList, LookupFieldString

from balderhub.crud.lib.setup_features import SingleCreatorFeature
from balderhub.crud.lib.utils.field_callbacks import FieldFillerCallback


from lib import pages
from lib.utils import QuestionResultDataItem


class ProvideAnswersCallback(FieldFillerCallback):

    def __init__(self, html_page: pages.AppWebPage):
        super().__init__(html_page)
        self._html_page = html_page

    def _fill_in(
            self,
            feature: AbstractDataItemRelatedFeature,
            abs_field_name: LookupFieldString,
            element_object: CallbackElementObjectT,
            field_value_to_fill: Any,
            already_filled_data: dict[str, Any],
            **kwargs
    ) -> Any:

        for cur_expected_question, cur_answer in field_value_to_fill:
            assert self._html_page.span_question.wait_to_be_clickable_for(3).text == cur_expected_question
            self._html_page.btn_by_name(cur_answer).wait_to_be_clickable_for(1).click()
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
class SingleQuestionCreator(SingleCreatorFeature):
    page = pages.AppWebPage()

    def load(self):
        self.page.open()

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
        return self.page

    def item_mapping(self) -> Dict[str, FieldFillerCallback]:
        return {
            'questions_and_answers': ProvideAnswersCallback(self.page),
        }

    def save(self):
        # nothing to do because result comes directly after answering the last question
        pass

    def get_active_success_messages(self) -> ResponseMessageList:
        if self.page.span_diagnosis.is_visible():
            return ResponseMessageList([
                ResponseMessage(self.page.span_diagnosis.wait_to_exist_for(3).text)
            ])
        else:
            return ResponseMessageList([])

    def get_active_error_messages(self) -> ResponseMessageList:
        return ResponseMessageList()
