<script setup>
import { ref } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },

    petTypeData: {
        type: Object,
        required: true
    }
})

const emit = defineEmits([
    'update:isDrawerOpen',
    'petTypeData',

])

const refForm = ref()
const breedsData = ref([])

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}

if (props.petTypeData) {
    breedsData.value = props.petTypeData.breeds;
}
</script>

<template>
    <VDialog width="300" height="300" :model-value="props.isDrawerOpen"
        @update:model-value="handleDrawerModelValueUpdate">
        <DialogCloseBtn @click="closeNavigationDrawer" />
        <VCard>
            <VCardTitle>{{ `${props.petTypeData.name} Breeds` }}</VCardTitle>
            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText style="padding: 0 !important; margin-bottom: 5px !important;">
                    </VCardText>

                    <VRow v-if="breedsData.length !== 0" v-for="(item, index) in breedsData" :key="index"
                        class="mainCard">
                        <VCol cols="12">
                            <div class="text">
                                {{ item?.toUpperCase?.() || item.breed  }}
                            </div>
                        </VCol>
                    </VRow>
                </VCard>
            </PerfectScrollbar>
        </VCard>
    </VDialog>
</template>

<style lang="css">
.mainCard {
    margin: 0px !important;
    display: flex !important;
    justify-content: space-around !important;
}

.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}

.selectCustomer {
    width: 35% !important;
}

.selectedCustomer {
    width: 25% !important;

}

.totalAmount {
    height: 40px;
    background-color: rgb(170, 168, 168);
    justify-content: center;
    display: flex;
    align-items: center;
}

.marginStyle {
    margin: 25px;
    line-height: 90px;
    color: #7367f0;
    cursor: pointer;
}
</style>