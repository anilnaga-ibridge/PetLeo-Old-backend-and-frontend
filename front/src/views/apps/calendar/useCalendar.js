import { useCalendarStore } from "@/views/apps/calendar/useCalendarStore";
import { useThemeConfig } from "@core/composable/useThemeConfig";
import { onMounted, ref, watch } from "vue";

import dayGridPlugin from "@fullcalendar/daygrid";
import interactionPlugin from "@fullcalendar/interaction";
import listPlugin from "@fullcalendar/list";
import timeGridPlugin from "@fullcalendar/timegrid";
import dayjs from "dayjs";


// Blank template for a new event
export const blankEvent = {
  id: null,
  title: "",
  user: "",
  customer: "",
  pet: "",
  boarder: "",
  booking_end: "",
  dropOffTime: "",
  booking_start: "",
  pickupTime: "",
  updatedAt: "",
  status: "",
  paymentStatus: "",
  price: "",
  dropAndPickupAddresses: "",
  additionalInfo: "",
  createdAt: "",
  customerDetail: [],
  petDetail: [],
  serviceProvider_detail: [],
  start: "",
  end: "",
  service: "",
};

export const useCalendar = (
  event,
  isEventHandlerSidebarActive,
  isLeftSidebarOpen
) => {
  const { isAppRtl } = useThemeConfig();
  const store = useCalendarStore();

  const refCalendar = ref();
  const calendarApi = ref(null);

  // Convert FullCalendar event to local event object
  const extractEventDataFromEventApi = (eventApi) => {
    const {
      id,
      title,
      service,
      extendedProps: {
        user,
        customer,
        pet,
        boarder,
        booking_end,
        dropOffTime,
        booking_start,
        pickupTime,
        updatedAt,
        status,
        paymentStatus,
        price,
        dropAndPickupAddresses,
        additionalInfo,
        createdAt,
        customerDetail,
        petDetail,
        serviceProvider_detail,
        start,
        end,
      },
    } = eventApi;

    return {
      id,
      title,
      service,
      user,
      customer,
      pet,
      boarder,
      booking_end,
      dropOffTime,
      booking_start,
      pickupTime,
      updatedAt,
      status,
      paymentStatus,
      price,
      dropAndPickupAddresses,
      additionalInfo,
      createdAt,
      start,
      end,
      customerDetail,
      petDetail,
      serviceProvider_detail,
    };
  };

  const fetchEvents = (info, successCallback) => {
    if (!info) return;
    //  store.fetchAvailableCalendars();
    store
      .fetchEvents()
      .then((res) => {
        const events = res.data.bookings;

        const mappedEvents = events.map((e) => ({
          id: e.petDetail.user,
          title: e.petDetail.petName,
          start: e.booking_start,
          end: e.booking_end,
          allDay: false,
          extendedProps: { ...e },
        }));

        successCallback(mappedEvents);
      })
      .catch((e) => {
        console.error("Error fetching calendar events:", e);
      });
  };

  // Update event visually on calendar
  const updateEventInCalendar = (updatedEvent) => {
    const eventInCalendar = calendarApi.value?.getEventById(updatedEvent.id);
    if (!eventInCalendar) return;
    eventInCalendar.setDates(
      new Date(updatedEvent.booking_start),
      new Date(updatedEvent.booking_end),
      { allDay: false }
    );

    for (const [key, value] of Object.entries(updatedEvent)) {
      if (key !== "start" && key !== "end") {
        eventInCalendar.setExtendedProp(key, value);
      }
    }
  };

  // Remove event from calendar
  const removeEventInCalendar = (eventId) => {
    const e = calendarApi.value?.getEventById(eventId);
    if (e) e.remove();
  };

  // Function to convert date to readable time format (HH:mm to h:mm A)
  const convertToReadableTime = (date) => {
    return dayjs(date).format("h:mm A");
  };

  const calendarOptions = {
    plugins: [dayGridPlugin, interactionPlugin, timeGridPlugin, listPlugin],
    initialView: "dayGridWeek",
    // initialView: "dayGridMonth",
    headerToolbar: {
      start: "drawerToggler,prev,next title",
      end: "dayGridMonth,timeGridWeek,timeGridDay,listMonth",
    },
    events: fetchEvents,
    allDay: false,
    editable: true,
    eventResizableFromStart: true,
    dragScroll: true,
    dayMaxEvents: 2,
    navLinks: true,
    forceEventDuration: true,
    eventClassNames({ event }) {
      const status = event.extendedProps.status;

      const colorMap = {
        pending: "warning",
        confirmed: "primary",
        completed: "success",
        cancelled: "error",
      };
      const color = colorMap[status] || "info";
      return [`bg-light-${color} text-${color}`];
    },
    eventClick({ event: clickedEvent }) {
      event.value = extractEventDataFromEventApi(clickedEvent);
      isEventHandlerSidebarActive.value = true;
    },
    dateClick(info) {
      event.value = {
        ...blankEvent,
        booking_start: info.dateStr,
        booking_end: info.dateStr,
      };
      isEventHandlerSidebarActive.value = true;
    },
    eventDrop({ event: droppedEvent }) {
      updateEvent(extractEventDataFromEventApi(droppedEvent));
    },
    eventResize({ event: resizedEvent }) {
      updateEvent(extractEventDataFromEventApi(resizedEvent));
    },
    customButtons: {
      drawerToggler: {
        text: "calendarDrawerToggler",
        click() {
          isLeftSidebarOpen.value = true;
        },
      },
    },

    eventContent({ event }) {
      // Convert booking_start and booking_end to only show time (not date)
      const title = event.title ? event.title.toUpperCase() : "";
      const formattedBookingStart = convertToReadableTime(
        event.extendedProps.booking_start
      );
      const formattedBookingEnd = convertToReadableTime(
        event.extendedProps.booking_end
      );

      // Display just the title (pet name or event title)
      return {
        html: `<div>
          <strong></strong>${formattedBookingStart}-
          <strong></strong>${formattedBookingEnd}<br/>
          <strong></strong>${title}<br/>
        <div>`,
      };
    },
  };

  const refetchEvents = () => {
    calendarApi.value?.refetchEvents();
  };
  // const addNewCalendarEvent = (e) => {
  //   store.addNewCalendarEvent(e).then(refetchEvents);
  // }

  const addEvent = (e) => {
    store.addEvent(e).then(refetchEvents);
  };

  const updateEvent = (e) => {
    store.updateEvent(e).then((res) => {
      updateEventInCalendar(res.data.event);
    });
  };

  const removeEvent = (id) => {
    store.removeEvent(id).then(() => {
      removeEventInCalendar(id);
    });
  };

  const jumpToDate = (date) => {
    calendarApi.value?.gotoDate(new Date(date));
  };

  onMounted(() => {
    calendarApi.value = refCalendar.value.getApi();
  });

  watch(
    isAppRtl,
    (val) => {
      calendarApi.value?.setOption("direction", val ? "rtl" : "ltr");
    },
    { immediate: true }
  );

  watch(() => store.selectedCalendars, refetchEvents);

  return {
    refCalendar,
    calendarOptions,
    refetchEvents,
    fetchEvents,
    addEvent,
    updateEvent,
    removeEvent,
    jumpToDate,
  };
};

// // FullCalendar options
// const calendarOptions = {
//   plugins: [dayGridPlugin, interactionPlugin, timeGridPlugin, listPlugin],
//   initialView: 'dayGridMonth',
//   headerToolbar: {
//     start: 'drawerToggler,prev,next title',
//     end: 'dayGridMonth,timeGridWeek,timeGridDay,listMonth',
//   },
//   events: fetchEvents,
//   editable: true,
//   eventResizableFromStart: true,
//   dragScroll: true,
//   dayMaxEvents: 2,
//   navLinks: true,
//   forceEventDuration: true,
//   eventClassNames({ event }) {
//     const status = event.extendedProps.status
//     const colorMap = {
//       pending: 'warning',
//       confirmed: 'primary',
//       completed: 'success',
//       cancelled: 'error',
//     }
//     const color = colorMap[status] || 'info'
//     return [`bg-light-${color} text-${color}`]
//   },
//   eventClick({ event: clickedEvent }) {
//     event.value = extractEventDataFromEventApi(clickedEvent)
//     isEventHandlerSidebarActive.value = true
//   },
//   dateClick(info) {
//     event.value = {
//       ...blankEvent,
//       booking_start: info.dateStr,
//       booking_end: info.dateStr,
//     }
//     isEventHandlerSidebarActive.value = true
//   },
//   eventDrop({ event: droppedEvent }) {
//     updateEvent(extractEventDataFromEventApi(droppedEvent))
//   },
//   eventResize({ event: resizedEvent }) {
//     updateEvent(extractEventDataFromEventApi(resizedEvent))
//   },
//   customButtons: {
//     drawerToggler: {
//       text: 'calendarDrawerToggler',
//       click() {
//         isLeftSidebarOpen.value = true
//       },
//     },
//   },
// }
