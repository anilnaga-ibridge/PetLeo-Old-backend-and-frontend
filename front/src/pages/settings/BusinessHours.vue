<script setup>
import appConfig from '@/services/appConfig';
import axios from '@axios';
import { ref, watch } from 'vue';

// const businessHoursConfig = ref([]);
const businessHoursConfig = ref([
    {
        id: 1,
        day_of_week: 'Monday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    },
    {
        id: 2,
        day_of_week: 'Tuesday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    },
    {
        id: 3,
        day_of_week: 'Wednesday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    },
    {
        id: 4,
        day_of_week: 'Thursday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    },
    {
        id: 5,
        day_of_week: 'Friday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    },
    {
        id: 6,
        day_of_week: 'Saturday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    },
    {
        id: 7,
        day_of_week: 'Sunday',
        opens_at: '',
        closes_at: '',
        is_day_off: false,
        breaks: []
    }
]);

const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const userId = appConfig.USER_ID

const handleResponseError = (error) => {
    console.error(error)
    const status = error.response?.data?.status
    snacMsg.value = error.response?.data?.error || 'An error occurred'
    isSnackbarVisible.value = true
    snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
    // Extract the success message from the response if available
    const successMessage = response.data?.message || 'Operation completed successfully.';

    // Update the snackbar message with the success message
    snacMsg.value = successMessage;
    isSnackbarVisible.value = true;
    snackbarColor.value = 'success';
}

const handleDayOffChange = (data) => {
    if (data.is_day_off) {
        data.opens_at = '';
        data.closes_at = '';
        // data.breaks = []
    } else {
        data.opens_at = ''
        data.closes_at = '';
    }
    if (data.breaks.length != 0) {
        // Filter out invalid breaks
        data.breaks = data.breaks.filter(breakItem => {
            return !(
                (!breakItem.start && !breakItem.end) || // Both start and end are empty
                (!breakItem.start && breakItem.end) || // Only end is present
                (breakItem.start && !breakItem.end)    // Only start is present
            );
        });

        // If the filtered list is empty, set it to an empty array
        if (data.breaks.length === 0) {
            data.breaks = [];
        }
    } else {
        data.breaks = [];
    }
};



const fetchBusinessHoursConfig = async () => {
    try {
        const response = await axios.post(`/api/auth/Settings/BusinessHoursConfig/fetch/?userId=${userId ?? appConfig.USER_ID}`,
{},
// {
//     headers: {
//         // Authorization: `Bearer ${accessToken}`,
//         "Content-Type": "application/json"
//     }
// }

        );
        if (response.status === 200 && response.data.length != 0) {
            businessHoursConfig.value = response.data;
        }
    } catch (error) {
        console.log(error);
        handleResponseError(error)

    }
}

watch(fetchBusinessHoursConfig, (oldvalue, newvalue) => {
    if (oldvalue != newvalue) {
        return newvalue;
    }
})

const addBreaks = (data) => {
    const id = data.id;
    const newBreak = {
        'start': '',
        'end': '',
    }

    const businessHour = businessHoursConfig.value.find(item => item.id === data.id);
    if (businessHour) {
        businessHour.breaks.push(newBreak);
    }

}

const submitMethod = async () => {
    const fullData = businessHoursConfig.value;

    // Validation logic
    const hasInvalidDayConfig = fullData.some((config) => {
        const { opens_at, closes_at, day_of_week, breaks, is_day_off } = config;

        if ((!opens_at && !closes_at) && !is_day_off) {
            alert(`Please specify open time, close time, or day off for ${day_of_week}.`);
            return true; // Invalid configuration
        }

        // Check if opens_at and closes_at are paired
        if ((opens_at && !closes_at) || (!opens_at && closes_at)) {
            alert(`Please ensure both 'opens_at' and 'closes_at' are provided for ${day_of_week || 'a day'}.`);
            return true; // Invalid configuration
        }

        // Check for invalid breaks data
        const hasInvalidBreak = breaks.some((breakItem, index) => {
            const { start, end } = breakItem;

            if (!start || !end || start.trim() === '' || end.trim() === '') {
                alert(`Invalid break times for ${day_of_week}. Ensure all breaks have valid start and end times.`);
                return true;
            }

            // Check if start time is before end time
            if (start >= end) {
                alert(`Invalid break times for ${day_of_week}. Start time should be earlier than end time.`);
                return true;
            }

            // Check for overlapping breaks
            const isOverlapping = breaks.some((otherBreak, otherIndex) => {
                if (index === otherIndex) return false; // Skip comparing the same break
                return (
                    (start < otherBreak.end && end > otherBreak.start) // Overlap condition
                );
            });

            if (isOverlapping) {
                alert(`Overlapping break times detected for ${day_of_week}. Please adjust the timings.`);
                return true;
            }

            return false;
        });

        if (hasInvalidBreak) {
            return true;
        }

        return false;
    });

    if (hasInvalidDayConfig) {
        return;
    }

    try {
        const response = await axios.post(`/api/auth/Settings/BusinessHoursConfig/update/?userId=${userId ?? appConfig.USER_ID}`, {
            fullData
        },
    // {
    //     headers: {
    //         // Authorization: `Bearer ${accessToken}`,
    //         "Content-Type": "application/json"
    //     }
    // }
    );
        if (response.status === 200) {
            handleResponseSuccess(response);
            await fetchBusinessHoursConfig();
        }
    } catch (error) {
        console.log(error);
        handleResponseError(error);
    }
};


const deleteBreak = async (day_of_week, breaksToDelete) => {
    try {
        const response = await axios.post(`/api/auth/Settings/BusinessHoursConfig/delete/?userId=${userId ?? appConfig.USER_ID}`, {
            fullData: [
                {
                    day_of_week,           // Pass the day of the week
                    breaks_to_delete: breaksToDelete // Pass the break(s) to delete
                }
            ]
        },
    // {
    //     headers: {
    //         // Authorization: `Bearer ${accessToken}`,
    //         "Content-Type": "application/json"
    //     }
    // }
    );

        if (response.status === 200) {
            snackbarColor.value = 'success';
            snacMsg.value = 'Break deleted successfully!';
            isSnackbarVisible.value = true;
            await fetchBusinessHoursConfig();  // Refresh data from the backend after deletion
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error);
    }
};

const removeBreak = (data, breakIndex) => {
    // Find the item in businessHoursConfig by its id
    const businessHour = businessHoursConfig.value.find(item => item.id === data.id);

    if (businessHour) {
        const breaksToDelete = [businessHour.breaks[breakIndex]]; // Get the break to delete by index

        // Remove the break locally (for UI purposes)
        businessHour.breaks.splice(breakIndex, 1);

        // Pass the relevant data (day_of_week and the break to delete) to the API
        deleteBreak(businessHour.day_of_week, breaksToDelete);

    }
};


watch(businessHoursConfig.value, (newValue, oldvalue) => {
    if (newValue) {
        businessHoursConfig.value = newValue
    }

});
</script>
<template>
    <section>

        <div v-for="data in businessHoursConfig" :key="index">
            <VCard class="mb-3">
                <VCardTitle>{{ data.day_of_week }}</VCardTitle>
                <VRow>
                    <VCol cols="4">
                        <AppDateTimePicker v-model="data.opens_at" label="Open Time" :config="{
                            enableTime: true, noCalendar: true, dateFormat: 'H:i'
                        }" :disabled="data.is_day_off" />
                    </VCol>

                    <VCol cols="4">
                        <AppDateTimePicker v-model="data.closes_at" label="Close Time"
                            :config="{ enableTime: true, noCalendar: true, dateFormat: 'H:i' }"
                            :disabled="data.is_day_off" />
                    </VCol>

                    <VCol cols="4">
                        <VCheckbox class="mt-6" v-model="data.is_day_off" label="Add day off"
                            @change="handleDayOffChange(data)" />
                    </VCol>
                </VRow>

                <VCardTitle v-if="data.breaks.length > 0">Breaks</VCardTitle>
                <div class="mb-5">

                    <VRow v-for="(b, breakIndex) in data.breaks" :key="breakIndex">
                        <VCol cols="4">
                            <AppDateTimePicker v-model="b.start"
                                :config="{ enableTime: true, noCalendar: true, dateFormat: 'H:i' }"
                                placeholder="Ex:11:00" :disabled="data.is_day_off" />
                        </VCol>
                        <VCol cols="4">
                            <AppDateTimePicker v-model="b.end"
                                :config="{ enableTime: true, noCalendar: true, dateFormat: 'H:i' }"
                                placeholder="Ex:11:25" :disabled="data.is_day_off" />
                        </VCol>
                        <VCol cols="4">
                            <VBtn color="primary" @click="removeBreak(data, breakIndex)">Remove</VBtn>
                        </VCol>
                    </VRow>
                    <VCol style="cursor: pointer !important;">
                        <VBtn @click="addBreaks(data)" color="primary" type="submit" :disabled="data.is_day_off">
                            + Add Breaks
                        </VBtn>
                    </VCol>

                </div>
            </VCard>
        </div>
        <VBtn @click="submitMethod" class="primary">Submit</VBtn>

        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div>
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary" @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>

</template>

<style lang="scss"></style>