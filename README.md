# ![Logo](assets/icon.png)  Counter For Messenger app

<p align="center">
<img alt="GitHub License" src="https://img.shields.io/badge/license-MIT-yellowgreen"> <img alt="GitHub all releases" src="https://img.shields.io/github/downloads/Kubis10/CounterForMessenger/total"> <img alt="GitHub release (latest by date)" src="https://img.shields.io/github/v/release/Kubis10/CounterForMessenger"> <img alt="GitHub issues" src="https://img.shields.io/github/issues/Kubis10/CounterForMessenger"> <img alt="GitHub Pull Requests" src="https://img.shields.io/github/issues-pr/Kubis10/CounterForMessenger"> <img alt="GitHub last commit" src="https://img.shields.io/github/last-commit/Kubis10/CounterForMessenger"> <img alt="GitHub Repo stars" src="https://img.shields.io/github/stars/Kubis10/CounterForMessenger"></p>

#### Counter For Messenger app is a free desktop app which count how many messages on Messenger you have and a lot more statistics.

![image](https://user-images.githubusercontent.com/50967586/211426399-263e03d0-cb17-4f00-adbf-018f451e277d.png)

You can check extensive and accurate statistics for each chat (group and private) that you won't find in any other application. Just double click. 

<p align="center">
<img src="https://github.com/Kubis10/CounterForMessenger/assets/50967586/435dcde8-6b89-4524-a18a-37ef2814f674" alt="files">
</p>

You can also check the number of messages for specific time intervals, so if you want to do a "messenger wrapped" this is the perfect app for that.

### If you are interested in contributing to this repository, pull requests are much appreciated.

## How to use

To use this app you need to download all(recomended) your data directly from Facebook (in JSON format), unzip all files and find one folder with all your messages. <a href="https://github.com/Kubis10/CounterForMessenger#how-to-download-messages">How to download my data?</a> 
You need to search for folder that look like this (rest of folders would be empty and doesn't contain message.json files):

<p align="center">
  <img src="https://github.com/user-attachments/assets/826f1f52-9507-4944-89ee-eb198f69a1fe" />
</p>

In messages folder you need to copy all folders from archived_threads, filtered_threads, e2ee_cutover and message_requests to inbox folder.

> [!IMPORTANT]
> If you downloaded from e2e messages inside the folder, which you indicate leter(inbox), create the "e2e" folder in inbox and paste the entire content of the "messages" directory there.

You will have probably structure like this:

<img alt="image" src="https://github.com/user-attachments/assets/694f2f56-359a-4bc8-8762-1513afd3450e" />


## Installation 

Download the latest version of **Counter For Messenger** from [GitHub](https://github.com/Kubis10/CounterForMessenger/releases).
Unzip the file and run the **CFM.exe** file.

## Developer documentation

The application is a Python desktop program using Tkinter, Pillow and
tkcalendar. To run it from source, install those dependencies in a Python
environment with Tkinter available, then run `python Main.py` from the repository
root. The working directory must contain `assets` and `langs`; the application
creates `config.txt` there when settings are saved.

Run the existing automated tests from the repository root with:

```shell
python -m unittest discover -s tests -v
```

### Architecture and data flow

```mermaid
flowchart TD
    User --> Config["ConfigurationPage / SettingsPopup"]
    Config --> Controller["MasterWindow: settings and extraction"]
    Controller <--> ConfigFile["config.txt"]
    User --> MainPage["MainPage: search, sorting and upload"]
    MainPage --> Loading["LoadingPopup"]
    Loading --> Controller
    Controller --> Regular["Conversation folders: JSON files"]
    Controller --> E2E["e2e folder: JSON files"]
    Controller --> Results["Conversation statistics"]
    Results --> Loading
    Loading --> MainPage
    MainPage --> Stats["StatisticsPopup"]
    Stats --> Controller
    MainPage --> Profile["ProfilePopup"]
    Controller --> Theme["ThemeManager and language modules"]
```

`Main.py` owns application state, reads configuration and extracts message
statistics. The `gui/` modules implement the configuration and main pages,
icons and themes; `popups/` contains loading, settings, profile, sorting and
statistics dialogs. `langs/` provides translated labels and `utils.py` contains
shared window and theme helpers. Exported messages are processed locally; avoid
committing personal exports or `config.txt`.

### Main functions

| Function | Responsibility |
| --- | --- |
| `MasterWindow.update_data()` / `load_data()` | Save and load the selected directory, name, language, dates and theme in `config.txt`. |
| `MasterWindow.extract_data(conversation)` | Read the JSON files in one conversation folder and calculate its statistics. |
| `MasterWindow.extract_e2e_data()` | Read JSON files directly in the `e2e` folder and aggregate them by contact name. |
| `MasterWindow.extract_all_conversations()` | Collect regular and E2EE conversations, merging matching private chats by normalized title. |
| `MasterWindow.extract_conversation(selection)` | Resolve a table selection to the corresponding conversation statistics. |
| `MainPage.upload_data()` / `LoadingPopup.load_conversations()` | Populate the conversation table and update profile totals. |
| `MainPage.search()` / `apply_multi_sort()` | Select matching rows and sort the displayed conversations. |
| `StatisticsPopup` | Display per-conversation totals, participant counts and message averages. |

Extraction returns a tuple containing the title, participant message counts,
chat type, message and character counts, call duration, sent-message count,
earliest included timestamp, photo/GIF/video/file counts and per-participant
character counts. Date filtering includes both selected days and uses the
computer's local time zone.

E2EE matching uses display names, not stable account identifiers; contacts with
the same name can be combined, and duplicate messages across exports are not
deduplicated. Unified `media` entries in newer exports are counted as photos
because their original media types are not available in that field.

## How to download messages

> [!IMPORTANT]
> Facebook has introduced E2EE (end-to-end encryption) to protect your conversations. End-to-end-encrypted conversation will have the e2ee part in the url, and default method will not be able to retrieve those conversations.

You can download a copy of all your end-to-end encrypted messages at any time if you’ve turned on secure storage in Messenger by:
1. On a computer, open facebook.com and then open Messenger tab and click &#x2022;&#x2022;&#x2022; next to the new chat icon
2. Click Privacy & safety.
3. Click End-to-end encrypted chats.
4. Click Message storage.
5. Below Manage secure storage, click Download secure storage data.
6. Enter your PIN or use a one-time code to restore your chat history.
7. Click Download file and enter your Facebook password when prompted.
8. Click Download. It may take several minutes to prepare your download file (if you have many messages it can take up much longer).

### If you want to download not encrypted chats and group chats
1. Select Settings & Privacy in the top right of Facebook, then click Settings.
1. In the left column, click Your Facebook Information.
1. Click on Download Your Information.
![fb1](https://user-images.githubusercontent.com/17026216/99185953-4e075300-274d-11eb-99f1-eb475a465652.png)
1. Deselect all and select "Messages" category by clicking the box on the right side.
1. I recomend you to select low quality and data range to all time for full result.
1. It is necessary to choose JSON format of your download request.
![fb2](https://user-images.githubusercontent.com/50967586/154365289-96fdd4e0-93a1-4ef7-8f40-20c32711fcd4.png)
1. Click Create File to confirm the download request.
1. Facebook will notify you when your copy will be ready to download. (It can take up to few days)
1. Go to the Available Files section.
1. Click Download and enter your password.

# Credits
### Inspired by [Counter-For-Messenger](https://github.com/ALiangLiang/Counter-for-Messenger) by ALiangLiang

# Licence

**Counter For Messenger** is licenced under [Beerwere](https://github.com/Kubis10/CounterForMessenger/blob/master/LICENSE).
Please see my [Portfolio](https://jakubprzybysz.netlify.app/) for more information.

