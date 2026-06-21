import os.path
import datetime
import argparse
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Scopes needed for read and write access to events
SCOPES = ['https://www.googleapis.com/auth/calendar.events']

def get_calendar_service(account_name):
    creds = None
    token_path = f'{account_name}_token.json'
    if os.path.exists(token_path):
        creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, 'w') as token:
            token.write(creds.to_json())
    return build('calendar', 'v3', credentials=creds)

def get_upcoming_events(service, days=7):
    now = datetime.datetime.utcnow()
    time_min = now.isoformat() + 'Z'
    time_max = (now + datetime.timedelta(days=days)).isoformat() + 'Z'
    events_result = service.events().list(
        calendarId='primary', timeMin=time_min, timeMax=time_max,
        singleEvents=True, orderBy='startTime'
    ).execute()
    return events_result.get('items', [])

def print_events(events, label):
    print(f"\n--- {label} ---")
    if not events:
        print('No upcoming events found.')
        return
    for event in events:
        start = event['start'].get('dateTime', event['start'].get('date'))
        end = event['end'].get('dateTime', event['end'].get('date'))
        print(f"{start} to {end} - {event.get('summary', 'Busy')}")

def add_event(service, title, start_time, end_time):
    # start_time and end_time expected in ISO format, e.g. 2026-05-04T09:00:00-05:00
    event = {
        'summary': title,
        'start': {
            'dateTime': start_time,
        },
        'end': {
            'dateTime': end_time,
        },
    }
    event = service.events().insert(calendarId='primary', body=event).execute()
    print(f"Event created: {event.get('htmlLink')}")

def delete_event(service, event_id):
    service.events().delete(calendarId='primary', eventId=event_id).execute()
    print(f"Event {event_id} deleted.")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Calendar Engine for Planning')
    parser.add_argument('action', choices=['read', 'add', 'delete'], help='Action to perform')
    parser.add_argument('--days', type=int, default=7, help='Days to read')
    parser.add_argument('--cal', choices=['personal'], default='personal', help='Which calendar')
    parser.add_argument('--title', type=str, help='Event title (for add)')
    parser.add_argument('--start', type=str, help='Start time ISO (for add)')
    parser.add_argument('--end', type=str, help='End time ISO (for add)')
    parser.add_argument('--id', type=str, help='Event ID (for delete)')
    args = parser.parse_args()

    # Ensure we look for credentials in the script directory
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

    if not os.path.exists("credentials.json"):
        print("ERROR: credentials.json not found! Please download from Google Cloud Console.")
        exit(1)

    elif args.action == 'delete':
        if not args.id:
            print("ERROR: --id is required to delete an event.")
            exit(1)
        try:
            service = get_calendar_service(args.cal)
            delete_event(service, args.id)
        except Exception as e:
            print(f"Failed to delete event: {e}")

    elif args.action == 'read':
        print(f"\nFetching schedule for next {args.days} days...")
        try:
            service = get_calendar_service('personal')
            events = get_upcoming_events(service, args.days)
            # Print with IDs for potential deletion
            print(f"\n--- Personal Calendar ---")
            if not events:
                print('No upcoming events found.')
            else:
                for event in events:
                    start = event['start'].get('dateTime', event['start'].get('date'))
                    end = event['end'].get('dateTime', event['end'].get('date'))
                    print(f"{event['id']} | {start} to {end} - {event.get('summary', 'Busy')}")
        except Exception as e:
            print(f"Failed to fetch personal calendar: {e}")
                
    elif args.action == 'add':
        if not all([args.title, args.start, args.end]):
            print("ERROR: --title, --start, and --end are required to add an event.")
            exit(1)
        try:
            service = get_calendar_service(args.cal)
            add_event(service, args.title, args.start, args.end)
        except Exception as e:
            print(f"Failed to add event: {e}")
