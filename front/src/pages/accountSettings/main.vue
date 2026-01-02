<script setup>
import { ref } from 'vue';
// import Profile from '../dashboards/profile.vue';
import Profile from '../serviceProvider/dashboards/profile.vue';
const currentTab = ref('Appetizers')
const userData = ref()

userData.value = JSON.parse(localStorage.getItem('userData'))

const tabItemText = 'hortbread chocolate bar marshmallow bear claw tiramisu chocolate cookie wafer. Gummies sweet brownie brownie marshmallow chocolate cake pastry. Topping macaroon shortbread liquorice dragée macaroon.'
const isOpenProfile = ref(false)
const details = () => {
    if (isOpenProfile.value) {
        isOpenProfile.value = false;
        setTimeout(() => {
            isOpenProfile.value = true
        }, 0);
    } else {
        isOpenProfile.value = true;
    }
}
</script>

<template>
    <VCard>
        <VTabs v-model="currentTab" fixed-tabs>
            <VTab>
                One
            </VTab>
            <VTab>
                Two
            </VTab>
            <VTab>
                Three
            </VTab>
        </VTabs>

        <VCardText>
            <VWindow v-model="currentTab">
                <VWindowItem>
                    <VTable class="text-no-wrap">
                        <thead>
                            <tr>
                                <th class="text-uppercase">
                                    <VIcon start style="height: 1.5em; width: 1.5em;"
                                        :icon="userData && userData.is_allFields_verified ? 'tabler-user-check' : 'tabler-user-cancel'"
                                        :class="userData && userData.is_allFields_verified ? 'icongreen' : 'iconred'" />
                                    {{ userData && userData.is_allFields_verified ? 'Complete' : 'Incomplete' }} Profile
                                </th>
                                <th @click="details" class="text-uppercase details">
                                    <VCol cols="12 justify-end">
                                        <VRow class="justify-end">
                                            <VBtn>Details</VBtn>
                                        </VRow>
                                    </VCol>
                                </th>
                            </tr>
                        </thead>
                    </VTable>

                </VWindowItem>
                <VWindowItem>
                    {{ tabItemText }}
                </VWindowItem>
                <VWindowItem>
                    {{ tabItemText }}
                </VWindowItem>

            </VWindow>
        </VCardText>
        <div v-if="isOpenProfile">
            <Profile />
        </div>
    </VCard>
</template>

<style lang="scss">
.details {
    cursor: pointer !important;
}
</style>